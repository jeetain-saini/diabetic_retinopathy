"""Password hashing (Argon2 preferred, bcrypt fallback) and JWT helpers."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# Argon2 is the primary scheme; bcrypt is accepted for verification/fallback.
pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")

ACCESS = "access"
REFRESH = "refresh"


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: Optional[str]) -> bool:
    if not hashed:
        return False
    try:
        return pwd_context.verify(plain, hashed)
    except Exception:
        return False


def _create_token(sub: str, token_type: str, ttl: timedelta, extra: Optional[dict] = None) -> tuple[str, str]:
    now = datetime.now(timezone.utc)
    jti = uuid.uuid4().hex
    payload: dict[str, Any] = {
        "sub": sub,
        "type": token_type,
        "jti": jti,
        "iat": now,
        "exp": now + ttl,
    }
    if extra:
        payload.update(extra)
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, jti


def create_access_token(user_id: str, role: str) -> str:
    token, _ = _create_token(
        user_id, ACCESS, timedelta(minutes=settings.access_token_ttl_minutes), {"role": role}
    )
    return token


def create_refresh_token(user_id: str) -> str:
    token, _ = _create_token(user_id, REFRESH, timedelta(days=settings.refresh_token_ttl_days))
    return token


def decode_token(token: str) -> dict:
    """Raises JWTError on invalid/expired tokens."""
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])


def hash_token(token: str) -> str:
    """Refresh tokens are stored only as SHA-256 hashes (revocable, never plaintext)."""
    return hashlib.sha256(token.encode()).hexdigest()


__all__ = [
    "hash_password", "verify_password", "create_access_token", "create_refresh_token",
    "decode_token", "hash_token", "JWTError", "ACCESS", "REFRESH",
]
