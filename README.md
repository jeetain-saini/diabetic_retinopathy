# RetinaIQ — Diabetic Retinopathy Analysis Platform

Enterprise-grade DR screening platform: a multi-agent LangGraph workflow grades
fundus images on the ICDR 0–4 scale via a **pluggable classifier** (Gemini today,
a specialized retinal CNN tomorrow), served by a layered async FastAPI backend.

> Full design — architecture, schema, API, frontend system, roadmap, security —
> lives in [`ARCHITECTURE.md`](./ARCHITECTURE.md).

## Status

| Area | State |
|------|-------|
| **Phase 1** — backend refactor, 6-agent workflow, classifier abstraction, full ORM schema, Docker | ✅ Done |
| **Phase 2** — persistence: SQLAlchemy 2.x, Alembic, repository/service layers, REST API, file storage, Redis-or-memory cache, live frontend integration | ✅ Done |
| **Phase 3** — JWT auth + refresh rotation, RBAC, audit logging, rate limiting, login/profile UI | ✅ Done |
| **Phase 4–5** — Next.js dashboard, scan workbench, analytics, dark/light | ✅ Done |
| **Phase 5.5** — Clinical redesign: command palette, worklist, scan review workspace + DICOM viewer, notes, assignment, activity feed, notifications, saved filters | ✅ Done |
| Phase 6 — PDF reporting + doctor sign-off | ⏳ Planned |
| Phase 7 — observability + CI/CD + Nginx | ⏳ Planned |

## Security (Phase 3)

JWT auth (Argon2-hashed passwords, 15-min access + 7-day rotating refresh tokens,
revocable, stored only as SHA-256 hashes). Strict RBAC — **admin / doctor /
technician** — enforced on every endpoint via dependency guards (`backend/app/auth/`).
Audit logging (`LOGIN`, `LOGOUT`, `TOKEN_REFRESH`, `FAILED_LOGIN`,
`PERMISSION_DENIED`, `CREATE/UPDATE/DELETE_PATIENT`, `UPLOAD_SCAN`, `VIEW_REPORT`,
`CREATE/UPDATE/DELETE_USER`) with actor, ip, request id. Rate limiting via slowapi
(auth 5/min, uploads 30/hour, general 120/min → `429` + `Retry-After`).

```bash
cd backend
../.venv/Scripts/alembic.exe upgrade head             # adds auth tables/columns
../.venv/python.exe -m app.scripts.seed_users         # demo accounts (below)
```

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@retinaiq.com | `Admin@12345` |
| Doctor | doctor@retinaiq.com | `Doctor@12345` |
| Technician | tech@retinaiq.com | `Tech@12345` |

Endpoints: `POST /api/auth/{login,logout,refresh}`, `GET /api/auth/me`,
`/api/users` (admin CRUD), `GET /api/admin/security-metrics`. The frontend has a
branded `/login`, `/profile`, route-gating `middleware.ts`, silent token refresh,
and role-aware navigation. Auth/RBAC/refresh/rate-limit covered by `pytest`.

## Database & migrations (Phase 2)

Models (`backend/app/models/`): **User, Patient, Scan, Report, AuditLog** —
dialect-portable (native UUID/JSONB on PostgreSQL, CHAR(36)/JSON on SQLite).
Local dev defaults to SQLite so it runs with **zero external services**; set
`DATABASE_URL` to a `postgresql+asyncpg://…` URL (or `docker compose up db`) for
production-grade Postgres with connection pooling.

```bash
cd backend
../.venv/Scripts/alembic.exe upgrade head           # create tables
../.venv/python.exe -m app.scripts.seed             # optional: seed live demo rows
```

REST API (under `/api`): `patients` (CRUD + search/sort/paginate), `scans`
(list/filter, `recent`, `high-risk`, upload→analyze→persist with **image-hash
dedup**), `reports`, and `analytics/dashboard` (cached). Uploaded images are
stored under `backend/uploads/{originals,thumbnails,reports}` and served at
`/uploads/...`. The frontend now reads exclusively from these endpoints via
TanStack Query — `lib/demo-data.ts` has been removed.

## The 6-agent workflow (`backend/app/workflow/`)

1. **Image Quality** — local blur (Laplacian variance) + illumination checks;
   ungradable images short-circuit *before* any paid model call.
2. **DR Classification** — `RetinaClassifier` backend (Gemini) grades ICDR 0–4.
3. **Findings Extraction** — normalizes findings to a controlled clinical vocabulary.
4. **Clinical Explanation** — Gemini narrative with deterministic template fallback.
5. **Recommendation** — deterministic, ICDR-aligned care pathway (auditable).
6. **Report Generation** — assembles the structured `ScanReport`.

## Run locally

```bash
# Python 3.11 env (already created at ./.venv)
./.venv/python.exe -m pip install -r backend/requirements.txt
cp .env.example .env            # put your Gemini key in GOOGLE_API_KEY

cd backend
../.venv/Scripts/uvicorn.exe app.main:app --reload --port 8000
```

- Structured API: `POST /api/v1/scans/analyze` (multipart `file`) → full `ScanReport`
- Legacy (backward-compatible): `POST /classify`
- Health: `GET /api/v1/health` · Readiness: `GET /api/v1/health/ready`
- OpenAPI docs: `http://127.0.0.1:8000/docs`
- Legacy UI: `http://127.0.0.1:8000/static/index.html`

## Frontend (Next.js dashboard)

```bash
cd frontend
npm install
npm run dev          # http://localhost:3000  (proxies to the API at :8000)
```

Premium dashboard: Next.js 16 + Tailwind v4 + shadcn-style UI + Framer Motion +
Recharts + sonner. Executive dashboard, drag-and-drop scan workbench with a live
6-agent pipeline stepper, retina zoom/fullscreen viewer, dark/light themes. Set
`NEXT_PUBLIC_API_BASE_URL` in `frontend/.env.local` to point at the backend.

## Test

```bash
cd backend && ../.venv/python.exe -m pytest -q   # offline; classifier mocked
```

## Docker (Phase 2+)

```bash
docker compose up --build      # api + postgres + redis
```

## Swapping the classifier (future-ready AI)

Implement the `RetinaClassifier` protocol (`backend/app/workflow/classifier/base.py`)
with an EfficientNet/ConvNeXt/ViT model, register it in `registry.py`, and set
`CLASSIFIER_BACKEND=onnx`. No workflow or API changes required. Gemini is retained
for findings/explanation regardless.
