from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.scan_note import ScanNote
from app.repositories.base import BaseRepository


class ScanNoteRepository(BaseRepository[ScanNote]):
    model = ScanNote

    async def for_scan(self, scan_id: uuid.UUID) -> list[ScanNote]:
        return list(
            (
                await self.session.scalars(
                    select(ScanNote).where(ScanNote.scan_id == scan_id).order_by(ScanNote.created_at.desc())
                )
            ).all()
        )
