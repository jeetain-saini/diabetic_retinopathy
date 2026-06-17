from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.core.storage import save_upload
from app.models.report import Report
from app.models.scan import Scan
from app.models.scan_note import ScanNote
from app.repositories.audit import AuditRepository
from app.repositories.report import ReportRepository
from app.repositories.scan import ScanRepository
from app.repositories.scan_note import ScanNoteRepository
from app.schemas.common import Page
from app.schemas.scan import ScanNoteOut, ScanOut
from app.services.serializers import scan_to_out
from app.workflow.graph import analyze

logger = get_logger("retinaiq.scan")


class ScanService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ScanRepository(session)
        self.reports = ReportRepository(session)
        self.notes = ScanNoteRepository(session)
        self.audit = AuditRepository(session)

    async def create_from_upload(
        self,
        *,
        image_bytes: bytes,
        mime_type: str,
        patient_id: Optional[uuid.UUID],
        actor_id: Optional[uuid.UUID],
    ) -> tuple[ScanOut, Optional[dict], bool]:
        """Run the workflow and persist. Returns (scan, full_report_json, deduplicated)."""
        from app.core.imaging import sha256_hex

        digest = sha256_hex(image_bytes)
        existing = await self.repo.get_by_hash(digest)
        if existing is not None:
            # Duplicate image — skip re-processing (and the paid model call).
            await self.audit.record(user_id=actor_id, action="scan.deduplicated",
                                    resource_type="scan", resource_id=str(existing.id))
            prior = await self.reports.get_by_scan(existing.id)
            return scan_to_out(existing), (prior.report_json if prior else None), True

        storage = save_upload(image_bytes, mime_type)
        report = await analyze(image_bytes, mime_type)
        gradable = report.quality.is_gradable

        scan = Scan(
            patient_id=patient_id,
            uploaded_by=actor_id,
            image_path=storage["image_path"],
            image_hash=storage["image_hash"],
            severity=report.label if gradable else None,
            confidence=report.confidence if gradable else None,
            findings_json=[f.model_dump() for f in report.findings],
            explanation=report.explanation.detail,
            recommendation=report.recommendation.model_dump(),
            quality_score=report.quality.quality_score,
            processing_time_ms=report.processing_ms,
            model_name=f"{report.classifier_backend}:{report.model_version}",
            status="completed" if gradable else "ungradable",
        )
        await self.repo.add(scan)

        report_json = report.model_dump(mode="json")
        await self.reports.add(Report(scan_id=scan.id, report_json=report_json))
        await self.audit.record(user_id=actor_id, action="scan.create",
                                resource_type="scan", resource_id=str(scan.id),
                                metadata={"severity": scan.severity, "hash": digest})

        # Reload with patient relationship for serialization.
        full = await self.repo.get_with_patient(scan.id)
        return scan_to_out(full or scan), report_json, False

    async def list(self, **kwargs) -> Page[ScanOut]:
        page = kwargs.pop("page")
        page_size = kwargs.pop("page_size")
        scans, total = await self.repo.list(page=page, page_size=page_size, **kwargs)
        return Page.build([scan_to_out(s) for s in scans], total, page, page_size)

    async def get(self, scan_id: uuid.UUID) -> ScanOut:
        scan = await self.repo.get_with_patient(scan_id)
        if not scan:
            raise NotFoundError("Scan not found")
        return scan_to_out(scan)

    async def recent(self, limit: int) -> list[ScanOut]:
        return [scan_to_out(s) for s in await self.repo.recent(limit)]

    async def high_risk(self, *, min_severity: int, limit: int) -> list[ScanOut]:
        return [scan_to_out(s) for s in await self.repo.high_risk(min_severity=min_severity, limit=limit)]

    async def assign(self, scan_id: uuid.UUID, assignee_id: Optional[uuid.UUID]) -> ScanOut:
        scan = await self.repo.get(scan_id)
        if not scan:
            raise NotFoundError("Scan not found")
        scan.assigned_to = assignee_id
        await self.session.flush()
        full = await self.repo.get_with_patient(scan_id)
        return scan_to_out(full or scan)

    async def list_notes(self, scan_id: uuid.UUID) -> list[ScanNoteOut]:
        notes = await self.notes.for_scan(scan_id)
        users = {u.id: u.full_name for u in await self._note_authors(notes)}
        return [
            ScanNoteOut(id=n.id, body=n.body, author_id=n.author_id,
                        author_name=users.get(n.author_id), created_at=n.created_at)
            for n in notes
        ]

    async def _note_authors(self, notes):
        from app.models.user import User
        ids = {n.author_id for n in notes if n.author_id}
        if not ids:
            return []
        from sqlalchemy import select
        return list((await self.session.scalars(select(User).where(User.id.in_(ids)))).all())

    async def add_note(self, scan_id: uuid.UUID, body: str, author_id: Optional[uuid.UUID]) -> ScanNoteOut:
        scan = await self.repo.get(scan_id)
        if not scan:
            raise NotFoundError("Scan not found")
        note = await self.notes.add(ScanNote(scan_id=scan_id, author_id=author_id, body=body))
        return ScanNoteOut(id=note.id, body=note.body, author_id=note.author_id,
                           author_name=None, created_at=note.created_at)
