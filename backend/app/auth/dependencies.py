"""Auth dependencies: identity extraction + RBAC guards."""

from __future__ import annotations

import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.permissions import Permission, Role, has_permission, permissions_for
from app.core.audit import write_audit
from app.core.database import get_session
from app.core.security import ACCESS, JWTError, decode_token
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Not authenticated",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_client_ip(request: Request) -> str:
    fwd = request.headers.get("X-Forwarded-For")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", request.headers.get("X-Request-ID", "-"))


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    if credentials is None:
        raise _UNAUTHORIZED
    try:
        payload = decode_token(credentials.credentials)
    except JWTError:
        raise _UNAUTHORIZED
    if payload.get("type") != ACCESS:
        raise _UNAUTHORIZED
    sub = payload.get("sub")
    if not sub:
        raise _UNAUTHORIZED
    try:
        user = await session.get(User, uuid.UUID(str(sub)))
    except ValueError:
        raise _UNAUTHORIZED
    if user is None or not user.is_active:
        raise _UNAUTHORIZED
    return user


def require(*perms: Permission):
    """Dependency factory: require all listed permissions (else 403 + audit)."""

    async def dependency(request: Request, user: User = Depends(get_current_user)) -> User:
        if not all(has_permission(user.role, p) for p in perms):
            await write_audit(
                user_id=user.id, action="PERMISSION_DENIED",
                resource_type=request.url.path,
                ip_address=get_client_ip(request), request_id=get_request_id(request),
                metadata={"required": [p.value for p in perms], "role": user.role},
            )
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You do not have permission to perform this action.")
        return user

    return dependency


def require_any(*perms: Permission):
    """Dependency factory: require at least one of the listed permissions."""

    async def dependency(request: Request, user: User = Depends(get_current_user)) -> User:
        if not any(has_permission(user.role, p) for p in perms):
            await write_audit(
                user_id=user.id, action="PERMISSION_DENIED",
                resource_type=request.url.path,
                ip_address=get_client_ip(request), request_id=get_request_id(request),
                metadata={"required_any": [p.value for p in perms], "role": user.role},
            )
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You do not have permission to perform this action.")
        return user

    return dependency


def require_role(*roles: Role):
    async def dependency(request: Request, user: User = Depends(get_current_user)) -> User:
        if user.role not in {r.value for r in roles}:
            await write_audit(
                user_id=user.id, action="PERMISSION_DENIED",
                resource_type=request.url.path,
                ip_address=get_client_ip(request), request_id=get_request_id(request),
                metadata={"required_roles": [r.value for r in roles], "role": user.role},
            )
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role.")
        return user

    return dependency


def me_permissions(user: User) -> list[str]:
    return sorted(p.value for p in permissions_for(user.role))
