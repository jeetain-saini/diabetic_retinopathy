from __future__ import annotations

from typing import Optional

from sqlalchemy import func, or_, select

from app.models.patient import Patient
from app.models.scan import Scan
from app.repositories.base import BaseRepository

_SORTABLE = {"created_at": Patient.created_at, "last_name": Patient.last_name,
             "patient_identifier": Patient.patient_identifier}


class PatientRepository(BaseRepository[Patient]):
    model = Patient

    async def get_by_identifier(self, identifier: str) -> Optional[Patient]:
        return await self.session.scalar(
            select(Patient).where(Patient.patient_identifier == identifier)
        )

    async def list(
        self,
        *,
        page: int,
        page_size: int,
        q: Optional[str] = None,
        sort: str = "created_at",
        order: str = "desc",
    ) -> tuple[list[tuple[Patient, int]], int]:
        scan_count = (
            select(Scan.patient_id, func.count().label("c"))
            .group_by(Scan.patient_id)
            .subquery()
        )
        stmt = select(Patient, func.coalesce(scan_count.c.c, 0)).outerjoin(
            scan_count, scan_count.c.patient_id == Patient.id
        )
        count_stmt = select(func.count()).select_from(Patient)

        if q:
            like = f"%{q.lower()}%"
            cond = or_(
                func.lower(Patient.first_name).like(like),
                func.lower(Patient.last_name).like(like),
                func.lower(Patient.patient_identifier).like(like),
            )
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        col = _SORTABLE.get(sort, Patient.created_at)
        stmt = stmt.order_by(col.desc() if order == "desc" else col.asc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)

        total = int(await self.session.scalar(count_stmt) or 0)
        rows = (await self.session.execute(stmt)).all()
        return [(r[0], r[1]) for r in rows], total
