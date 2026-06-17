"""Independent audit-log writer.

Writes in its own DB session/transaction so security events (failed logins,
permission denials) are persisted even when the originating request is rejected
and its transaction rolls back.
"""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_sessionmaker
from app.core.logging import get_logger
from app.models.audit_log import AuditLog

logger = get_logger("retinaiq.audit")


def record_audit(
    session: AsyncSession,
    *,
    action: str,
    resource_type: str,
    user_id: Optional[uuid.UUID] = None,
    resource_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    request_id: Optional[str] = None,
    metadata: Optional[dict] = None,
) -> None:
    """Add an audit entry to the *request* session (commits atomically with it).

    Use for success-path events; avoids cross-session write-lock contention.
    """
    session.add(AuditLog(
        user_id=user_id, action=action, resource_type=resource_type,
        resource_id=resource_id, ip_address=ip_address, request_id=request_id,
        metadata_json=metadata,
    ))


async def write_audit(
    *,
    action: str,
    resource_type: str,
    user_id: Optional[uuid.UUID] = None,
    resource_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    request_id: Optional[str] = None,
    metadata: Optional[dict] = None,
) -> None:
    sessionmaker = get_sessionmaker()
    try:
        async with sessionmaker() as session:
            session.add(AuditLog(
                user_id=user_id, action=action, resource_type=resource_type,
                resource_id=resource_id, ip_address=ip_address, request_id=request_id,
                metadata_json=metadata,
            ))
            await session.commit()
    except Exception as exc:  # never let audit failure break the request
        if hasattr(logger, "warning"):
            logger.warning("audit_write_failed", action=action, error=str(exc))
