from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.patient import Patient
from app.repositories.audit import AuditRepository
from app.repositories.patient import PatientRepository
from app.schemas.common import Page
from app.schemas.patient import PatientCreate, PatientOut, PatientUpdate
from app.services.serializers import patient_to_out


class PatientService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PatientRepository(session)
        self.audit = AuditRepository(session)

    async def list(self, *, page: int, page_size: int, q: Optional[str], sort: str, order: str) -> Page[PatientOut]:
        rows, total = await self.repo.list(page=page, page_size=page_size, q=q, sort=sort, order=order)
        items = [patient_to_out(p, c) for p, c in rows]
        return Page.build(items, total, page, page_size)

    async def get(self, patient_id: uuid.UUID) -> PatientOut:
        patient = await self.repo.get(patient_id)
        if not patient:
            raise NotFoundError("Patient not found")
        return patient_to_out(patient, len(patient.scans))

    async def create(self, data: PatientCreate, actor_id: Optional[uuid.UUID]) -> PatientOut:
        if await self.repo.get_by_identifier(data.patient_identifier):
            raise ConflictError("A patient with this identifier already exists")
        patient = Patient(**data.model_dump())
        await self.repo.add(patient)
        await self.audit.record(user_id=actor_id, action="patient.create",
                                resource_type="patient", resource_id=str(patient.id))
        return patient_to_out(patient, 0)

    async def update(self, patient_id: uuid.UUID, data: PatientUpdate, actor_id: Optional[uuid.UUID]) -> PatientOut:
        patient = await self.repo.get(patient_id)
        if not patient:
            raise NotFoundError("Patient not found")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(patient, field, value)
        await self.session.flush()
        await self.audit.record(user_id=actor_id, action="patient.update",
                                resource_type="patient", resource_id=str(patient.id))
        return patient_to_out(patient, len(patient.scans))

    async def delete(self, patient_id: uuid.UUID, actor_id: Optional[uuid.UUID]) -> None:
        patient = await self.repo.get(patient_id)
        if not patient:
            raise NotFoundError("Patient not found")
        await self.repo.delete(patient)
        await self.audit.record(user_id=actor_id, action="patient.delete",
                                resource_type="patient", resource_id=str(patient_id))
