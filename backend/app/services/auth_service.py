from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import record_audit, write_audit
from app.core.config import settings
from app.core.security import (
    REFRESH,
    JWTError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_token,
    verify_password,
)
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.auth import TokenResponse

_INVALID = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
_BAD_REFRESH = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.tokens = RefreshTokenRepository(session)

    async def _issue(self, user) -> TokenResponse:
        access = create_access_token(str(user.id), user.role)
        refresh = create_refresh_token(str(user.id))
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_ttl_days)
        await self.tokens.create(user_id=user.id, token_hash=hash_token(refresh), expires_at=expires_at)
        return TokenResponse(
            access_token=access,
            refresh_token=refresh,
            expires_in=settings.access_token_ttl_minutes * 60,
        )

    async def login(self, email: str, password: str, *, ip: str, request_id: str) -> TokenResponse:
        user = await self.users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            await write_audit(action="FAILED_LOGIN", resource_type="auth",
                              user_id=user.id if user else None, resource_id=email,
                              ip_address=ip, request_id=request_id)
            raise _INVALID
        if not user.is_active:
            await write_audit(action="FAILED_LOGIN", resource_type="auth", user_id=user.id,
                              resource_id=email, ip_address=ip, request_id=request_id,
                              metadata={"reason": "account_disabled"})
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")

        user.last_login_at = datetime.now(timezone.utc)
        tokens = await self._issue(user)
        record_audit(self.session, action="LOGIN", resource_type="auth", user_id=user.id,
                     ip_address=ip, request_id=request_id)
        return tokens

    async def refresh(self, refresh_token: str, *, ip: str, request_id: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except JWTError:
            raise _BAD_REFRESH
        if payload.get("type") != REFRESH:
            raise _BAD_REFRESH

        token_hash = hash_token(refresh_token)
        record = await self.tokens.get_active(token_hash)
        if record is None:
            raise _BAD_REFRESH
        user = await self.users.get(record.user_id)
        if user is None or not user.is_active:
            raise _BAD_REFRESH

        # Rotation: revoke the used refresh token and issue a fresh pair.
        await self.tokens.revoke(token_hash)
        tokens = await self._issue(user)
        record_audit(self.session, action="TOKEN_REFRESH", resource_type="auth", user_id=user.id,
                     ip_address=ip, request_id=request_id)
        return tokens

    async def logout(self, user_id, refresh_token: str | None, *, ip: str, request_id: str) -> None:
        if refresh_token:
            await self.tokens.revoke(hash_token(refresh_token))
        else:
            await self.tokens.revoke_all_for_user(user_id)
        record_audit(self.session, action="LOGOUT", resource_type="auth", user_id=user_id,
                     ip_address=ip, request_id=request_id)
