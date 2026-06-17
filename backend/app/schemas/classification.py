"""Pydantic DTOs that form the API contract for the analysis workflow."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class QualityReport(BaseModel):
    is_gradable: bool
    quality_score: float = Field(ge=0, le=1)
    blur_variance: float
    brightness: float
    contrast: float
    flags: list[str] = Field(default_factory=list)
    reason: Optional[str] = None


class Finding(BaseModel):
    name: str
    description: str


class ClassificationResult(BaseModel):
    """Output of any `RetinaClassifier` backend (Gemini today, CNN tomorrow)."""

    model_config = {"protected_namespaces": ()}

    label: int = Field(ge=0, le=4)
    class_name: str
    confidence: float = Field(ge=0, le=1)
    risk_score: float = Field(ge=0, le=100, default=0)
    raw_findings: list[str] = Field(default_factory=list)
    rationale: str = ""
    backend: str = "gemini"
    model_version: str = ""


class ClinicalExplanation(BaseModel):
    summary: str
    detail: str


class Recommendation(BaseModel):
    referral_recommended: bool
    urgency: str
    follow_up_interval: str
    actions: list[str] = Field(default_factory=list)


class ScanReport(BaseModel):
    """The complete, structured result returned to the client."""

    model_config = {"protected_namespaces": ()}

    label: int
    class_name: str
    confidence: float
    risk_score: float
    referral_recommended: bool
    quality: QualityReport
    findings: list[Finding]
    explanation: ClinicalExplanation
    recommendation: Recommendation
    classifier_backend: str
    model_version: str
    processing_ms: int


class ClassifyResponse(BaseModel):
    """Backward-compatible response: superset of the original prototype shape."""

    label: int
    class_name: str
    confidence: float
    findings: list[str]
    explanation: str
    referral_recommended: bool
    # New, richer fields:
    risk_score: float = 0
    quality: Optional[QualityReport] = None
    recommendation: Optional[Recommendation] = None
    processing_ms: int = 0
    classifier_backend: str = "gemini"
