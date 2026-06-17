from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select

from app.api.deps import SessionDep
from app.auth.dependencies import require_any
from app.auth.permissions import Permission
from app.models.audit_log import AuditLog
from app.models.user import User

router = APIRouter(prefix="/activity", tags=["activity"])

# Audit actions that are meaningful as a human-readable activity feed.
_FEED_ACTIONS = {
    "LOGIN", "UPLOAD_SCAN", "ASSIGN_SCAN", "ADD_NOTE", "VIEW_REPORT",
    "CREATE_PATIENT", "UPDATE_PATIENT", "DELETE_PATIENT",
    "CREATE_USER", "UPDATE_USER", "DELETE_USER",
}


@router.get("")
async def activity_feed(
    session: SessionDep,
    limit: int = Query(20, ge=1, le=100),
    _: User = Depends(require_any(Permission.VIEW_ANALYTICS, Permission.VIEW_REPORTS)),
):
    rows = (
        await session.execute(
            select(AuditLog, User.full_name)
            .outerjoin(User, User.id == AuditLog.user_id)
            .where(AuditLog.action.in_(_FEED_ACTIONS))
            .order_by(AuditLog.created_at.desc())
            .limit(limit)
        )
    ).all()
    return [
        {
            "id": str(log.id),
            "action": log.action,
            "actor_name": name,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log, name in rows
    ]
