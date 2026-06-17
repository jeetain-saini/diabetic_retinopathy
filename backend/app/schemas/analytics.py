from __future__ import annotations

from pydantic import BaseModel


class SeverityBucket(BaseModel):
    label: int
    name: str
    value: int


class ScansPerDay(BaseModel):
    day: str           # ISO date
    scans: int
    high_risk: int


class DashboardAnalytics(BaseModel):
    total_scans: int
    high_risk_cases: int
    average_confidence: float
    average_processing_time: float        # ms
    severity_distribution: list[SeverityBucket]
    scans_per_day: list[ScansPerDay]
