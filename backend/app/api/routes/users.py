from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status

from app.api.deps import PaginationDep, SessionDep
from app.auth.dependencies import get_client_ip, get_request_id, require
from app.auth.permissions import Permission
from app.core.audit import record_audit
from app.models.user import User
from app.schemas.common import Page
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.user_service import UserService

# Every route here requires MANAGE_USERS (admin only).
router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(require(Permission.MANAGE_USERS))])


@router.get("", response_model=Page[UserOut])
async def list_users(session: SessionDep, pg: PaginationDep, q: Optional[str] = Query(None)):
    return await UserService(session).list(page=pg.page, page_size=pg.page_size, q=q)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(request: Request, data: UserCreate, session: SessionDep,
                      actor: User = Depends(require(Permission.MANAGE_USERS))):
    user = await UserService(session).create(data)
    record_audit(session, action="CREATE_USER", resource_type="user", resource_id=str(user.id),
                 user_id=actor.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
    return user


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: uuid.UUID, session: SessionDep):
    return await UserService(session).get(user_id)


@router.put("/{user_id}", response_model=UserOut)
async def update_user(request: Request, user_id: uuid.UUID, data: UserUpdate, session: SessionDep,
                      actor: User = Depends(require(Permission.MANAGE_USERS))):
    user = await UserService(session).update(user_id, data)
    record_audit(session, action="UPDATE_USER", resource_type="user", resource_id=str(user_id),
                 user_id=actor.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(request: Request, user_id: uuid.UUID, session: SessionDep,
                      actor: User = Depends(require(Permission.MANAGE_USERS))):
    await UserService(session).delete(user_id)
    record_audit(session, action="DELETE_USER", resource_type="user", resource_id=str(user_id),
                 user_id=actor.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
