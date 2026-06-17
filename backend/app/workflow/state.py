"""Typed state passed between LangGraph agents."""

from __future__ import annotations

from typing import Optional, TypedDict

from app.schemas.classification import (
    ClassificationResult,
    ClinicalExplanation,
    Finding,
    QualityReport,
    Recommendation,
    ScanReport,
)


class WorkflowState(TypedDict, total=False):
    # Inputs
    image_bytes: bytes
    mime_type: str
    image_sha256: str

    # Per-agent outputs
    quality: QualityReport
    classification: ClassificationResult
    findings: list[Finding]
    explanation: ClinicalExplanation
    recommendation: Recommendation
    report: ScanReport

    # Telemetry / control
    timings: dict[str, float]
    error: Optional[str]
