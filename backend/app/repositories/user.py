from __future__ import annotations

from typing import Optional

from sqlalchemy import func, or_, select

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> Optional[User]:
        return await self.session.scalar(select(User).where(User.email == email.lower()))

    async def list(self, *, page: int, page_size: int, q: Optional[str] = None) -> tuple[list[User], int]:
        stmt = select(User)
        count_stmt = select(func.count()).select_from(User)
        if q:
            like = f"%{q.lower()}%"
            cond = or_(func.lower(User.email).like(like), func.lower(User.full_name).like(like))
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)
        stmt = stmt.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        total = int(await self.session.scalar(count_stmt) or 0)
        users = list((await self.session.scalars(stmt)).all())
        return users, total

    async def count_active(self) -> int:
        return int(await self.session.scalar(
            select(func.count()).select_from(User).where(User.is_active.is_(True))
        ) or 0)
