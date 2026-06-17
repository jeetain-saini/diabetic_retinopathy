from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status

from app.api.deps import PaginationDep, PatientServiceDep, SessionDep
from app.auth.dependencies import get_client_ip, get_request_id, require, require_any
from app.auth.permissions import Permission, has_permission
from app.core.audit import record_audit
from app.models.user import User
from app.schemas.common import Page
from app.schemas.patient import PatientCreate, PatientOut, PatientUpdate

router = APIRouter(prefix="/patients", tags=["patients"])


def _limit_fields(out: PatientOut, user: User) -> PatientOut:
    """Technicians (VIEW_LIMITED_PATIENTS only) get redacted contact info."""
    if not has_permission(user.role, Permission.VIEW_PATIENTS):
        out.phone = None
        out.notes = None
    return out


@router.get("", response_model=Page[PatientOut])
async def list_patients(
    svc: PatientServiceDep,
    pg: PaginationDep,
    q: Optional[str] = Query(None, description="Search name or identifier"),
    sort: str = Query("created_at"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    user: User = Depends(require_any(Permission.VIEW_PATIENTS, Permission.VIEW_LIMITED_PATIENTS)),
):
    page = await svc.list(page=pg.page, page_size=pg.page_size, q=q, sort=sort, order=order)
    page.items = [_limit_fields(p, user) for p in page.items]
    return page


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
async def create_patient(request: Request, data: PatientCreate, svc: PatientServiceDep, session: SessionDep,
                         user: User = Depends(require(Permission.CREATE_PATIENTS))):
    patient = await svc.create(data, user.id)
    record_audit(session, action="CREATE_PATIENT", resource_type="patient", resource_id=str(patient.id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
    return patient


@router.get("/{patient_id}", response_model=PatientOut)
async def get_patient(
    patient_id: uuid.UUID,
    svc: PatientServiceDep,
    user: User = Depends(require_any(Permission.VIEW_PATIENTS, Permission.VIEW_LIMITED_PATIENTS)),
):
    return _limit_fields(await svc.get(patient_id), user)


@router.put("/{patient_id}", response_model=PatientOut)
async def update_patient(request: Request, patient_id: uuid.UUID, data: PatientUpdate, svc: PatientServiceDep,
                         session: SessionDep, user: User = Depends(require(Permission.MANAGE_PATIENTS))):
    patient = await svc.update(patient_id, data, user.id)
    record_audit(session, action="UPDATE_PATIENT", resource_type="patient", resource_id=str(patient_id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
    return patient


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_patient(request: Request, patient_id: uuid.UUID, svc: PatientServiceDep,
                         session: SessionDep, user: User = Depends(require(Permission.MANAGE_PATIENTS))):
    await svc.delete(patient_id, user.id)
    record_audit(session, action="DELETE_PATIENT", resource_type="patient", resource_id=str(patient_id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
