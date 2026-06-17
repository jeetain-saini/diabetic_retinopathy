from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import func, select

from app.models.report import Report
from app.repositories.base import BaseRepository


class ReportRepository(BaseRepository[Report]):
    model = Report

    async def get_by_scan(self, scan_id: uuid.UUID) -> Optional[Report]:
        return await self.session.scalar(select(Report).where(Report.scan_id == scan_id))

    async def list(self, *, page: int, page_size: int) -> tuple[list[Report], int]:
        total = int(await self.session.scalar(select(func.count()).select_from(Report)) or 0)
        rows = list(
            (
                await self.session.scalars(
                    select(Report).order_by(Report.created_at.desc())
                    .offset((page - 1) * page_size).limit(page_size)
                )
            ).all()
        )
        return rows, total
