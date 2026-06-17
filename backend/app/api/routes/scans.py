import mimetypes
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status

from app.api.deps import PaginationDep, ScanServiceDep, SessionDep
from app.auth.dependencies import get_client_ip, get_request_id, require, require_any
from app.auth.permissions import Permission, has_permission
from app.core.audit import record_audit
from app.core.config import settings
from app.core.ratelimit import limiter
from app.models.user import User
from app.schemas.common import Page
from app.schemas.scan import AssignRequest, ScanCreateResponse, ScanNoteCreate, ScanNoteOut, ScanOut
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/scans", tags=["scans"])


def _assigned_filter(user: User) -> Optional[uuid.UUID]:
    """Technicians (no VIEW_SCANS) only see scans they uploaded."""
    return None if has_permission(user.role, Permission.VIEW_SCANS) else user.id


@router.get("", response_model=Page[ScanOut])
async def list_scans(
    svc: ScanServiceDep,
    pg: PaginationDep,
    patient_id: Optional[uuid.UUID] = Query(None),
    severity: Optional[int] = Query(None, ge=0, le=4),
    min_severity: Optional[int] = Query(None, ge=0, le=4),
    status_: Optional[str] = Query(None, alias="status"),
    mine: bool = Query(False, description="Only scans assigned to me"),
    sort: str = Query("created_at"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    user: User = Depends(require_any(Permission.VIEW_SCANS, Permission.VIEW_ASSIGNED_SCANS)),
):
    return await svc.list(page=pg.page, page_size=pg.page_size, patient_id=patient_id,
                          severity=severity, min_severity=min_severity, status=status_,
                          uploaded_by=_assigned_filter(user),
                          assigned_to=user.id if mine else None, sort=sort, order=order)


@router.get("/recent", response_model=list[ScanOut])
async def recent_scans(svc: ScanServiceDep, limit: int = Query(10, ge=1, le=50),
                       _: User = Depends(require(Permission.VIEW_SCANS))):
    return await svc.recent(limit)


@router.get("/high-risk", response_model=list[ScanOut])
async def high_risk_scans(svc: ScanServiceDep, limit: int = Query(10, ge=1, le=50),
                          _: User = Depends(require(Permission.VIEW_SCANS))):
    return await svc.high_risk(min_severity=settings.high_risk_min_severity, limit=limit)


@router.get("/{scan_id}", response_model=ScanOut)
async def get_scan(scan_id: uuid.UUID, svc: ScanServiceDep,
                   user: User = Depends(require_any(Permission.VIEW_SCANS, Permission.VIEW_ASSIGNED_SCANS))):
    scan = await svc.get(scan_id)
    if not has_permission(user.role, Permission.VIEW_SCANS) and scan.uploaded_by != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not assigned to you.")
    return scan


@router.post("", response_model=ScanCreateResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.rate_limit_upload)
async def create_scan(
    request: Request,
    svc: ScanServiceDep,
    session: SessionDep,
    file: UploadFile = File(...),
    patient_id: Optional[uuid.UUID] = Form(None),
    user: User = Depends(require(Permission.UPLOAD_SCANS)),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Image exceeds maximum allowed size.")
    mime = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "image/jpeg"

    try:
        scan, report, dedup = await svc.create_from_upload(
            image_bytes=data, mime_type=mime, patient_id=patient_id, actor_id=user.id
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Analysis failed: {exc}")

    record_audit(session, action="UPLOAD_SCAN", resource_type="scan", resource_id=str(scan.id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request),
                 metadata={"deduplicated": dedup})
    await AnalyticsService.invalidate()
    return ScanCreateResponse(scan=scan, report=report, deduplicated=dedup)


@router.post("/{scan_id}/assign", response_model=ScanOut)
async def assign_scan(request: Request, scan_id: uuid.UUID, body: AssignRequest, svc: ScanServiceDep,
                      session: SessionDep,
                      user: User = Depends(require_any(Permission.MANAGE_SCANS, Permission.VIEW_SCANS))):
    scan = await svc.assign(scan_id, body.assignee_id)
    record_audit(session, action="ASSIGN_SCAN", resource_type="scan", resource_id=str(scan_id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request),
                 metadata={"assignee": str(body.assignee_id) if body.assignee_id else None})
    return scan


@router.get("/{scan_id}/notes", response_model=list[ScanNoteOut])
async def list_notes(scan_id: uuid.UUID, svc: ScanServiceDep,
                     _: User = Depends(require_any(Permission.VIEW_SCANS, Permission.VIEW_ASSIGNED_SCANS))):
    return await svc.list_notes(scan_id)


@router.post("/{scan_id}/notes", response_model=ScanNoteOut, status_code=status.HTTP_201_CREATED)
async def add_note(request: Request, scan_id: uuid.UUID, body: ScanNoteCreate, svc: ScanServiceDep,
                   session: SessionDep,
                   user: User = Depends(require_any(Permission.VIEW_SCANS, Permission.VIEW_ASSIGNED_SCANS))):
    note = await svc.add_note(scan_id, body.body, user.id)
    record_audit(session, action="ADD_NOTE", resource_type="scan", resource_id=str(scan_id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
    return note
