"""Dependency-injection wiring for the API layer."""

from __future__ import annotations

import uuid
from typing import Annotated, Optional

from fastapi import Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.models.user import User
from app.services.analytics_service import AnalyticsService
from app.services.patient_service import PatientService
from app.services.report_service import ReportService
from app.services.scan_service import ScanService

SessionDep = Annotated[AsyncSession, Depends(get_session)]


class Pagination:
    def __init__(
        self,
        page: int = Query(1, ge=1),
        page_size: int = Query(settings.default_page_size, ge=1, le=settings.max_page_size),
    ) -> None:
        self.page = page
        self.page_size = page_size


PaginationDep = Annotated[Pagination, Depends(Pagination)]


async def get_current_user_id(session: SessionDep) -> Optional[uuid.UUID]:
    """Phase 2 placeholder. Phase 3 replaces this with JWT-derived identity.

    Returns the seeded default user so uploads/audit get an actor.
    """
    user = await session.scalar(select(User).order_by(User.created_at).limit(1))
    return user.id if user else None


CurrentUserId = Annotated[Optional[uuid.UUID], Depends(get_current_user_id)]


def get_patient_service(session: SessionDep) -> PatientService:
    return PatientService(session)


def get_scan_service(session: SessionDep) -> ScanService:
    return ScanService(session)


def get_report_service(session: SessionDep) -> ReportService:
    return ReportService(session)


def get_analytics_service(session: SessionDep) -> AnalyticsService:
    return AnalyticsService(session)


PatientServiceDep = Annotated[PatientService, Depends(get_patient_service)]
ScanServiceDep = Annotated[ScanService, Depends(get_scan_service)]
ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]
AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]
