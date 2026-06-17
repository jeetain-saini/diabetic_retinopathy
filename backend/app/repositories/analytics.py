from __future__ import annotations

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.scan import Scan


class AnalyticsRepository:
    """Read-only aggregate queries for the dashboard."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def totals(self) -> dict:
        threshold = settings.high_risk_min_severity
        row = (
            await self.session.execute(
                select(
                    func.count(Scan.id),
                    func.coalesce(func.sum(case((Scan.severity >= threshold, 1), else_=0)), 0),
                    func.coalesce(func.avg(Scan.confidence), 0.0),
                    func.coalesce(func.avg(Scan.processing_time_ms), 0.0),
                ).where(Scan.severity.is_not(None))
            )
        ).one()
        return {
            "total_scans": int(row[0] or 0),
            "high_risk_cases": int(row[1] or 0),
            "average_confidence": float(row[2] or 0.0),
            "average_processing_time": float(row[3] or 0.0),
        }

    async def severity_distribution(self) -> dict[int, int]:
        rows = (
            await self.session.execute(
                select(Scan.severity, func.count()).where(Scan.severity.is_not(None))
                .group_by(Scan.severity)
            )
        ).all()
        return {int(label): int(count) for label, count in rows}

    async def scans_per_day(self, days: int = 7) -> dict[str, dict]:
        threshold = settings.high_risk_min_severity
        day_expr = func.date(Scan.created_at)
        rows = (
            await self.session.execute(
                select(
                    day_expr,
                    func.count(),
                    func.coalesce(func.sum(case((Scan.severity >= threshold, 1), else_=0)), 0),
                )
                .group_by(day_expr)
                .order_by(day_expr)
            )
        ).all()
        out: dict[str, dict] = {}
        for d, total, high in rows:
            key = str(d)[:10]
            out[key] = {"scans": int(total), "high_risk": int(high)}
        return out
