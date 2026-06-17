from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.common import Page
from app.schemas.user import UserCreate, UserOut, UserUpdate


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)
        self.tokens = RefreshTokenRepository(session)

    async def list(self, *, page: int, page_size: int, q: str | None) -> Page[UserOut]:
        users, total = await self.repo.list(page=page, page_size=page_size, q=q)
        return Page.build([UserOut.model_validate(u) for u in users], total, page, page_size)

    async def get(self, user_id: uuid.UUID) -> UserOut:
        user = await self.repo.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        return UserOut.model_validate(user)

    async def create(self, data: UserCreate) -> UserOut:
        if await self.repo.get_by_email(data.email):
            raise ConflictError("A user with this email already exists")
        user = User(
            email=str(data.email).lower(),
            full_name=data.full_name,
            role=data.role.value,
            is_active=data.is_active,
            hashed_password=hash_password(data.password),
        )
        await self.repo.add(user)
        return UserOut.model_validate(user)

    async def update(self, user_id: uuid.UUID, data: UserUpdate) -> UserOut:
        user = await self.repo.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.role is not None:
            user.role = data.role.value
        if data.is_active is not None:
            user.is_active = data.is_active
            if not data.is_active:  # disabling an account revokes its sessions
                await self.tokens.revoke_all_for_user(user.id)
        if data.password:
            user.hashed_password = hash_password(data.password)
            await self.tokens.revoke_all_for_user(user.id)
        await self.session.flush()
        return UserOut.model_validate(user)

    async def delete(self, user_id: uuid.UUID) -> None:
        user = await self.repo.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        await self.tokens.revoke_all_for_user(user.id)
        await self.repo.delete(user)
