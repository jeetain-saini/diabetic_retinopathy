from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.scan import Scan
from app.repositories.base import BaseRepository

_SORTABLE = {"created_at": Scan.created_at, "severity": Scan.severity,
             "confidence": Scan.confidence}


class ScanRepository(BaseRepository[Scan]):
    model = Scan

    async def get_with_patient(self, id_) -> Optional[Scan]:
        return await self.session.scalar(
            select(Scan).options(selectinload(Scan.patient), selectinload(Scan.assignee)).where(Scan.id == id_)
        )

    async def get_by_hash(self, image_hash: str) -> Optional[Scan]:
        return await self.session.scalar(
            select(Scan)
            .options(selectinload(Scan.patient), selectinload(Scan.assignee))
            .where(Scan.image_hash == image_hash)
            .order_by(Scan.created_at.desc())
            .limit(1)
        )

    async def list(
        self,
        *,
        page: int,
        page_size: int,
        patient_id: Optional[uuid.UUID] = None,
        severity: Optional[int] = None,
        min_severity: Optional[int] = None,
        status: Optional[str] = None,
        uploaded_by: Optional[uuid.UUID] = None,
        assigned_to: Optional[uuid.UUID] = None,
        sort: str = "created_at",
        order: str = "desc",
    ) -> tuple[list[Scan], int]:
        stmt = select(Scan).options(selectinload(Scan.patient), selectinload(Scan.assignee))
        count_stmt = select(func.count()).select_from(Scan)

        conds = []
        if patient_id is not None:
            conds.append(Scan.patient_id == patient_id)
        if uploaded_by is not None:
            conds.append(Scan.uploaded_by == uploaded_by)
        if assigned_to is not None:
            conds.append(Scan.assigned_to == assigned_to)
        if severity is not None:
            conds.append(Scan.severity == severity)
        if min_severity is not None:
            conds.append(Scan.severity >= min_severity)
        if status is not None:
            conds.append(Scan.status == status)
        for c in conds:
            stmt = stmt.where(c)
            count_stmt = count_stmt.where(c)

        col = _SORTABLE.get(sort, Scan.created_at)
        stmt = stmt.order_by(col.desc() if order == "desc" else col.asc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)

        total = int(await self.session.scalar(count_stmt) or 0)
        scans = list((await self.session.scalars(stmt)).all())
        return scans, total

    async def recent(self, limit: int) -> list[Scan]:
        return list(
            (
                await self.session.scalars(
                    select(Scan).options(selectinload(Scan.patient), selectinload(Scan.assignee))
                    .order_by(Scan.created_at.desc()).limit(limit)
                )
            ).all()
        )

    async def high_risk(self, *, min_severity: int, limit: int) -> list[Scan]:
        return list(
            (
                await self.session.scalars(
                    select(Scan).options(selectinload(Scan.patient), selectinload(Scan.assignee))
                    .where(Scan.severity >= min_severity)
                    .order_by(Scan.created_at.desc()).limit(limit)
                )
            ).all()
        )
