"""Liveness and readiness probes."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(tags=["system"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "app": settings.app_name, "env": settings.environment}


@router.get("/health/ready")
async def ready() -> dict:
    """Readiness: in Phase 2+ this pings DB + Redis + model availability."""
    checks = {"classifier_backend": settings.classifier_backend,
              "gemini_key_present": bool(settings.google_api_key)}
    return {"status": "ready", "checks": checks}
