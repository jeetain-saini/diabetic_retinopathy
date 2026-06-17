# RetinaIQ — Diabetic Retinopathy Analysis Platform

> Enterprise architecture for a commercial-grade DR screening platform used by
> hospitals, clinics, ophthalmologists, and diagnostic centers.

This document is the single source of truth for the platform design. It covers
all ten deliverables: architecture, folder structure, database schema, API
design, frontend design system, roadmap, code changes, migration plan,
performance strategy, and the security checklist.

---

## 1. System Architecture

### 1.1 High-level topology

```
                         ┌──────────────────────────┐
                         │        Nginx (TLS)        │  ── HTTPS, gzip, rate-limit edge
                         └────────────┬──────────────┘
              ┌───────────────────────┼───────────────────────┐
              ▼                                               ▼
   ┌────────────────────┐                        ┌──────────────────────────┐
   │  Next.js frontend  │  ── SSR/ISR dashboard  │      FastAPI backend     │
   │  (App Router)      │  ── calls /api/v1/*     │  (async, DI, layered)    │
   └────────────────────┘                        └────────────┬─────────────┘
                                                              │
          ┌───────────────────────────────┬──────────────────┼───────────────────┐
          ▼                               ▼                  ▼                   ▼
 ┌─────────────────┐          ┌───────────────────┐  ┌──────────────┐   ┌────────────────┐
 │  PostgreSQL     │          │      Redis        │  │  Object store │   │  LangGraph     │
 │  (system of     │          │  cache + broker + │  │  (S3/MinIO    │   │  agent runtime │
 │   record)       │          │   rate-limit)     │  │  for images)  │   │  (Gemini /CNN) │
 └─────────────────┘          └───────────────────┘  └──────────────┘   └────────────────┘
                                       ▲
                              ┌────────┴─────────┐
                              │  Worker (jobs):   │  ── async scan processing,
                              │  arq / Celery     │     PDF render, audit flush
                              └───────────────────┘
```

### 1.2 Layered backend (clean architecture)

```
API layer (FastAPI routers)         ── HTTP, validation, auth guards, DI wiring
   │  depends on
Service layer (use-cases)           ── business logic, transactions, orchestration
   │  depends on
Repository layer (data access)      ── SQLAlchemy queries, no business logic
   │  depends on
Domain + Infra                      ── ORM models, LangGraph workflow, cache, storage
```

Rules:
- Routers never touch the ORM directly — they call services.
- Services never build SQL — they call repositories.
- The LangGraph workflow is infrastructure invoked by `ScanService`; it knows
  nothing about HTTP or the database.
- Everything below the API layer is `async` and unit-testable without a server.

### 1.3 Pluggable classification (future-ready AI)

The single most important architectural seam. Classification sits behind a
`RetinaClassifier` protocol:

```python
class RetinaClassifier(Protocol):
    name: str
    async def classify(self, image: bytes, mime_type: str) -> ClassificationResult: ...
```

- `GeminiClassifier` — current implementation (multimodal LLM).
- `OnnxClassifier` / `TorchClassifier` — future EfficientNet / ConvNeXt / ViT
  retinal model, same signature.
- A `registry` selects the backend from `settings.CLASSIFIER_BACKEND`.

Swapping Gemini for a specialized CNN means writing one new class and changing
one env var — **no call-site changes**. Gemini is retained for findings
extraction, explanation, and report generation regardless of the classifier.

---

## 2. Folder Structure

```
retinaiq/
├── ARCHITECTURE.md
├── docker-compose.yml
├── docker-compose.prod.yml
├── Makefile
├── .env.example
│
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml / requirements.txt
│   ├── alembic.ini
│   ├── alembic/                     # migrations
│   └── app/
│       ├── main.py                  # app factory, middleware, router mount
│       ├── core/
│       │   ├── config.py            # pydantic-settings
│       │   ├── database.py          # async engine + session
│       │   ├── security.py          # JWT, password hashing, RBAC deps
│       │   ├── logging.py           # structlog config + request tracing
│       │   ├── cache.py             # Redis client + cache decorators
│       │   └── exceptions.py        # typed app errors + handlers
│       ├── models/                  # SQLAlchemy ORM (system of record)
│       │   ├── base.py user.py role.py patient.py scan.py
│       │   ├── report.py audit_log.py setting.py
│       ├── schemas/                 # Pydantic DTOs (API contracts)
│       ├── repositories/            # data access (repository pattern)
│       ├── services/                # use-cases (service layer)
│       ├── workflow/                # LangGraph multi-agent pipeline
│       │   ├── state.py             # typed graph state
│       │   ├── graph.py             # build_graph(): 6-node DAG
│       │   ├── agents/              # one module per agent
│       │   │   ├── quality.py classification.py findings.py
│       │   │   ├── explanation.py report.py recommendation.py
│       │   └── classifier/          # pluggable backends
│       │       ├── base.py gemini.py registry.py
│       ├── api/
│       │   ├── deps.py              # DI: db session, current user, roles
│       │   └── v1/
│       │       ├── router.py
│       │       └── endpoints/       # auth scans patients reports analytics admin
│       └── workers/                 # arq tasks (async jobs)
│
└── frontend/                        # Next.js 14 (App Router)
    ├── app/                         # routes: (auth) (dashboard) layouts
    ├── components/                  # ui/ (shadcn) + feature components
    ├── lib/                         # api client, hooks, utils
    ├── styles/                      # tailwind + design tokens
    └── tests/
```

---

## 3. Database Schema (PostgreSQL)

All tables: UUID PKs, `created_at`/`updated_at` (UTC), soft-delete where
relevant, and indexes on every foreign key + common filter column.

```
roles
  id PK · name (admin|doctor|technician) UNIQUE · description · permissions JSONB

users
  id PK · email UNIQUE · hashed_password · full_name · role_id FK→roles
  is_active · last_login_at · created_at · updated_at
  IX(email), IX(role_id)

patients
  id PK · mrn UNIQUE (medical record no) · first_name · last_name · dob · sex
  phone · email · diabetes_type · diagnosis_year · notes
  created_by FK→users · created_at · updated_at
  IX(mrn), IX(last_name), IX(created_by)

scans
  id PK · patient_id FK→patients · uploaded_by FK→users
  image_url · image_sha256 (dedup) · mime_type · width · height · file_size
  status (queued|processing|completed|failed|ungradable)
  quality_score · quality_flags JSONB
  label (0-4) · class_name · confidence · risk_score
  findings JSONB · explanation TEXT
  classifier_backend · model_version · processing_ms
  created_at · updated_at
  IX(patient_id), IX(status), IX(label), IX(image_sha256), IX(created_at)

reports
  id PK · scan_id FK→scans UNIQUE · patient_id FK→patients
  pdf_url · summary · recommendations JSONB · follow_up_interval
  reviewed_by FK→users (doctor) · review_status (pending|approved|amended)
  review_notes · signed_at · signature_hash
  created_at · updated_at
  IX(scan_id), IX(patient_id), IX(review_status)

audit_logs
  id PK · actor_id FK→users · action · entity_type · entity_id
  ip_address · user_agent · metadata JSONB · created_at
  IX(actor_id), IX(entity_type, entity_id), IX(created_at)

settings
  id PK · key UNIQUE · value JSONB · description · updated_by FK→users · updated_at

refresh_tokens
  id PK · user_id FK→users · token_hash · expires_at · revoked_at · created_at
  IX(user_id), IX(token_hash)
```

ERD relationships: `users *—1 roles`, `patients 1—* scans`, `scans 1—1 reports`,
`users 1—* scans` (uploader), `users 1—* reports` (reviewer), everything
`*—1 users` audited.

---

## 4. API Design (`/api/v1`)

REST, JSON, async, OpenAPI-documented. Auth via `Authorization: Bearer <JWT>`.

```
Auth
  POST   /auth/register            (admin only) create user
  POST   /auth/login               → access + refresh tokens
  POST   /auth/refresh             rotate refresh → new access
  POST   /auth/logout              revoke refresh
  GET    /auth/me                  current profile

Patients                          (doctor, technician r; doctor w)
  GET    /patients                 list + search + filter + pagination
  POST   /patients                 register patient
  GET    /patients/{id}            profile
  PATCH  /patients/{id}            update
  GET    /patients/{id}/timeline   merged scans + reports + notes
  POST   /patients/{id}/notes      add note

Scans                             (technician upload; all read assigned)
  POST   /scans                    multipart upload → 202, returns scan_id (queued)
  GET    /scans                    list + filter (status,label,patient,date)
  GET    /scans/{id}               detail incl. workflow result
  GET    /scans/{id}/status        poll processing status
  POST   /scans/{id}/reprocess     re-run workflow

Reports                           (doctor review/sign)
  GET    /reports/{id}             structured report
  GET    /reports/{id}/pdf         rendered PDF (streamed)
  POST   /reports/{id}/review      approve/amend + notes
  POST   /reports/{id}/sign        digital signature

Analytics                         (admin, doctor)
  GET    /analytics/overview       KPIs: volume, high-risk %, avg confidence, p95 latency
  GET    /analytics/scans          time series (by day/severity)
  GET    /analytics/severity       distribution
  GET    /analytics/performance    model + processing metrics

Admin                             (admin)
  GET/POST/PATCH/DELETE /admin/users
  GET/PATCH             /admin/settings
  GET                   /admin/audit-logs

System
  GET    /health     liveness     GET /health/ready  readiness (db+redis+gemini)
  GET    /metrics    Prometheus
```

Conventions: cursor/limit pagination, `RFC 7807` problem+json errors,
idempotent uploads via `image_sha256`, `X-Request-ID` echoed on every response.

---

## 5. Frontend Design System

**Stack:** Next.js 14 App Router · TypeScript · TailwindCSS · shadcn/ui ·
Framer Motion · TanStack Query · Recharts · next-themes · sonner (toasts) ·
react-dropzone · zod + react-hook-form.

**Design language** (Stripe / Linear / Vercel):
- **Typography:** Inter (UI) + Geist Mono (numbers/IDs). Tight tracking on
  headings, tabular-nums for metrics.
- **Color tokens** (HSL CSS vars, light + dark):
  - `background`, `foreground`, `card`, `muted`, `border`
  - `primary` = clinical indigo `#4f46e5`
  - Severity scale: `No DR` emerald · `Mild` lime · `Moderate` amber ·
    `Severe` orange · `Proliferative` red
- **Radius:** `lg` (12px) cards, `md` inputs. **Shadows:** soft, layered.
- **Motion:** 150–250ms ease-out; page transitions, card stagger, number
  count-ups, skeleton shimmer.
- **Components:** AppShell (sidebar + topbar), MetricCard, SeverityBadge,
  ConfidenceRing, ScanDropzone, RetinaViewer (zoom/fullscreen), DataTable
  (sortable/filterable), SeverityDistributionChart, ScanVolumeChart,
  ReportPreview, ThemeToggle.

**Key screens:** Login → Executive Dashboard → Scans (table + detail drawer) →
New Scan (dropzone → preview → live workflow stepper → result) → Patients →
Patient profile (timeline) → Reports (preview + sign) → Admin (users/settings/audit).

---

## 6. Implementation Roadmap

| Phase | Scope | Outcome |
|------|-------|---------|
| **1 (this PR)** | Backend refactor: structure, config, 6-agent workflow, classifier abstraction, full ORM schema, Docker/Compose | Runnable AI core + production skeleton |
| **2** | Persistence + API: Alembic migrations, repositories, services, scans/patients endpoints, Redis cache, async jobs | Data-backed REST API |
| **3** | Security: JWT + refresh, RBAC, audit logging, rate limiting, secure uploads | Multi-user, role-gated platform |
| **4** | Frontend foundation: Next.js + Tailwind + shadcn + theme + auth + AppShell | Premium shell, login, dashboard |
| **5** | Frontend features: dropzone + viewer, scan workflow UI, patients, analytics charts | Full clinician UX |
| **6** | Reporting: PDF generation, doctor review/sign flow | Professional reports |
| **7** | Observability + CI/CD: structlog, Prometheus, tracing, GitHub Actions, Nginx prod | Production deploy |

---

## 7. Code Changes (delivered in Phase 1)

See the `backend/app/` tree: `core/config.py`, `core/logging.py`,
`core/database.py`, the `workflow/` package (state, graph, 6 agents,
classifier registry), `models/` (7 tables), expanded `schemas/`, and the
rewritten `main.py`. Infra: `Dockerfile`, `docker-compose.yml`, `Makefile`.

---

## 8. Migration Plan (from prototype)

1. **Preserve behavior:** the old `POST /classify` keeps working, now routed
   through the new multi-agent graph (backward-compatible response superset).
2. **No data loss:** prototype had no DB; new schema is additive. First Alembic
   revision creates all tables (Phase 2).
3. **Config:** `.env` keys are a superset of the old ones (`GOOGLE_API_KEY`,
   `GEMINI_MODEL` retained). New keys have safe defaults.
4. **Cutover:** run new backend alongside; once Phase 4 frontend lands, retire
   `static/index.html`.
5. **Rollback:** Phase 1 changes are isolated under `backend/`; the legacy
   entrypoint remains until Phase 2 migrations are applied.

---

## 9. Performance Optimization Strategy

- **Async everywhere:** non-blocking FastAPI handlers; image processing and
  Gemini calls run in worker jobs so the API returns `202` immediately.
- **Image compression before Gemini:** downscale to ≤1024px longest edge +
  JPEG q≈85 (Pillow) — cuts upload tokens/latency 60-80% with no diagnostic loss.
- **Local quality gate:** blur (Laplacian variance) + illumination checks run in
  numpy *before* any LLM call — ungradable images never hit the paid API.
- **Redis caching:** classification keyed by `image_sha256` (identical re-uploads
  are free); analytics aggregates cached with short TTL.
- **DB:** indexes on all FKs + filter columns; pagination; `selectinload` to
  avoid N+1; connection pooling.
- **Frontend:** ISR/SSR, route-level code splitting, lazy-loaded charts/viewer,
  skeletons, optimistic updates, TanStack Query caching.
- **Targets:** API p95 < 150ms (excluding model), end-to-end scan < 4s p95.

---

## 10. Security Checklist

- [ ] JWT access (short TTL) + rotating refresh tokens (hashed at rest, revocable)
- [ ] RBAC enforced via FastAPI dependencies on every route (admin/doctor/technician)
- [ ] Passwords hashed with bcrypt/argon2; no secrets in code (pydantic-settings)
- [ ] File validation: MIME + magic-byte sniff, size cap, image re-encode to strip
      EXIF/payloads, randomized stored filenames, antivirus hook point
- [ ] Rate limiting at Nginx edge + per-user Redis token bucket
- [ ] Full audit log on every mutating action (actor, ip, entity, before/after)
- [ ] CORS locked to known origins; security headers (HSTS, CSP, X-Frame-Options)
- [ ] TLS-only (HTTPS) in prod; HTTP→HTTPS redirect at Nginx
- [ ] SQL injection safe (parameterized via SQLAlchemy); input validated by Pydantic
- [ ] PHI handling: encryption at rest (DB + object store), least-privilege DB user,
      no PHI in logs, configurable data-retention
- [ ] Dependency scanning + secret scanning in CI; pinned versions
- [ ] Principle of least privilege for service accounts and API keys
```

