from typing import Optional

from fastapi import APIRouter, Depends, Request, Response

from app.api.deps import SessionDep
from app.auth.dependencies import get_client_ip, get_current_user, get_request_id, me_permissions
from app.core.config import settings
from app.core.ratelimit import limiter
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest, TokenResponse
from app.schemas.user import MeOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE = "rq_refresh"


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=token,
        max_age=settings.refresh_token_ttl_days * 86400,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/api/auth",
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_auth)
async def login(request: Request, response: Response, body: LoginRequest, session: SessionDep):
    svc = AuthService(session)
    tokens = await svc.login(
        str(body.email), body.password,
        ip=get_client_ip(request), request_id=get_request_id(request),
    )
    _set_refresh_cookie(response, tokens.refresh_token)
    return tokens


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_auth)
async def refresh(request: Request, response: Response, session: SessionDep, body: Optional[RefreshRequest] = None):
    token = (body.refresh_token if body else None) or request.cookies.get(REFRESH_COOKIE)
    svc = AuthService(session)
    tokens = await svc.refresh(token or "", ip=get_client_ip(request), request_id=get_request_id(request))
    _set_refresh_cookie(response, tokens.refresh_token)
    return tokens


@router.post("/logout")
async def logout(request: Request, response: Response, session: SessionDep,
                 user: User = Depends(get_current_user)):
    token = request.cookies.get(REFRESH_COOKIE)
    await AuthService(session).logout(
        user.id, token, ip=get_client_ip(request), request_id=get_request_id(request)
    )
    response.delete_cookie(REFRESH_COOKIE, path="/api/auth")
    return {"detail": "Logged out"}


@router.get("/me", response_model=MeOut)
async def me(user: User = Depends(get_current_user)):
    out = MeOut.model_validate(user)
    out.permissions = me_permissions(user)
    return out
