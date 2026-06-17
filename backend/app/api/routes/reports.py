from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Request

from app.api.deps import PaginationDep, ReportServiceDep, SessionDep
from app.auth.dependencies import get_client_ip, get_request_id, require
from app.auth.permissions import Permission
from app.core.audit import record_audit
from app.models.user import User
from app.schemas.common import Page
from app.schemas.report import ReportOut

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=Page[ReportOut])
async def list_reports(svc: ReportServiceDep, pg: PaginationDep,
                       _: User = Depends(require(Permission.VIEW_REPORTS))):
    return await svc.list(page=pg.page, page_size=pg.page_size)


@router.get("/{report_id}", response_model=ReportOut)
async def get_report(request: Request, report_id: uuid.UUID, svc: ReportServiceDep, session: SessionDep,
                     user: User = Depends(require(Permission.VIEW_REPORTS))):
    report = await svc.get(report_id)
    record_audit(session, action="VIEW_REPORT", resource_type="report", resource_id=str(report_id),
                 user_id=user.id, ip_address=get_client_ip(request), request_id=get_request_id(request))
    return report
