from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from app.api.deps import SessionDep
from app.auth.dependencies import require
from app.auth.permissions import Permission
from app.models.audit_log import AuditLog
from app.models.user import User

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require(Permission.SYSTEM_SETTINGS))])


async def _count_action(session, action: str) -> int:
    return int(await session.scalar(
        select(func.count()).select_from(AuditLog).where(AuditLog.action == action)
    ) or 0)


@router.get("/security-metrics")
async def security_metrics(session: SessionDep) -> dict:
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    active_users = int(await session.scalar(
        select(func.count()).select_from(User).where(User.is_active.is_(True))
    ) or 0)
    logins_today = int(await session.scalar(
        select(func.count()).select_from(AuditLog)
        .where(AuditLog.action == "LOGIN", AuditLog.created_at >= today)
    ) or 0)
    return {
        "active_users": active_users,
        "failed_logins": await _count_action(session, "FAILED_LOGIN"),
        "logins_today": logins_today,
        "permission_denials": await _count_action(session, "PERMISSION_DENIED"),
        "upload_counts": await _count_action(session, "UPLOAD_SCAN"),
    }
