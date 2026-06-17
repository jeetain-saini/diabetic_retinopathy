from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import get_cache
from app.core.config import settings
from app.domain.clinical import CLASS_NAMES
from app.repositories.analytics import AnalyticsRepository
from app.schemas.analytics import DashboardAnalytics, ScansPerDay, SeverityBucket

_CACHE_KEY = "analytics:dashboard"


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = AnalyticsRepository(session)

    async def dashboard(self) -> DashboardAnalytics:
        cache = get_cache()
        cached = await cache.get(_CACHE_KEY)
        if cached:
            return DashboardAnalytics(**cached)

        totals = await self.repo.totals()
        dist = await self.repo.severity_distribution()
        per_day = await self.repo.scans_per_day()

        severity_distribution = [
            SeverityBucket(label=i, name=CLASS_NAMES[i], value=int(dist.get(i, 0)))
            for i in range(5)
        ]

        # Fill the last 7 days, even when there are no scans.
        today = date.today()
        scans_per_day = []
        for offset in range(6, -1, -1):
            d = today - timedelta(days=offset)
            key = d.isoformat()
            entry = per_day.get(key, {"scans": 0, "high_risk": 0})
            scans_per_day.append(ScansPerDay(day=key, scans=entry["scans"], high_risk=entry["high_risk"]))

        result = DashboardAnalytics(
            total_scans=totals["total_scans"],
            high_risk_cases=totals["high_risk_cases"],
            average_confidence=round(totals["average_confidence"], 4),
            average_processing_time=round(totals["average_processing_time"], 1),
            severity_distribution=severity_distribution,
            scans_per_day=scans_per_day,
        )
        await cache.set(_CACHE_KEY, result.model_dump(), settings.dashboard_cache_ttl)
        return result

    @staticmethod
    async def invalidate() -> None:
        await get_cache().delete_prefix("analytics:")
