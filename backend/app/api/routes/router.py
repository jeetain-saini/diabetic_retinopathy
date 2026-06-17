"""Aggregate Phase 2 REST router, mounted at /api."""

from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text

from app.api.deps import SessionDep
from app.api.routes import activity, admin, analytics, auth, patients, reports, scans, users
from app.core.cache import get_cache
from app.core.config import settings

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(admin.router)
api_router.include_router(patients.router)
api_router.include_router(scans.router)
api_router.include_router(reports.router)
api_router.include_router(analytics.router)
api_router.include_router(activity.router)


@api_router.get("/health", tags=["system"])
async def health() -> dict:
    return {"status": "ok", "app": settings.app_name, "env": settings.environment}


@api_router.get("/health/ready", tags=["system"])
async def ready(session: SessionDep) -> dict:
    checks: dict[str, str] = {}
    try:
        await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as exc:  # noqa: BLE001
        checks["database"] = f"error: {exc}"
    cache = get_cache()
    checks["cache"] = type(cache).__name__
    checks["classifier_backend"] = settings.classifier_backend
    status = "ready" if checks.get("database") == "ok" else "degraded"
    return {"status": status, "checks": checks}
