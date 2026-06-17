from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.repositories.report import ReportRepository
from app.schemas.common import Page
from app.schemas.report import ReportOut


class ReportService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = ReportRepository(session)

    async def list(self, *, page: int, page_size: int) -> Page[ReportOut]:
        rows, total = await self.repo.list(page=page, page_size=page_size)
        items = [ReportOut.model_validate(r) for r in rows]
        return Page.build(items, total, page, page_size)

    async def get(self, report_id: uuid.UUID) -> ReportOut:
        report = await self.repo.get(report_id)
        if not report:
            raise NotFoundError("Report not found")
        return ReportOut.model_validate(report)
