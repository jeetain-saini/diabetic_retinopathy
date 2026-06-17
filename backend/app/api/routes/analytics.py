from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import AnalyticsServiceDep
from app.auth.dependencies import require
from app.auth.permissions import Permission
from app.models.user import User
from app.schemas.analytics import DashboardAnalytics

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=DashboardAnalytics)
async def dashboard(svc: AnalyticsServiceDep, _: User = Depends(require(Permission.VIEW_ANALYTICS))):
    return await svc.dashboard()
