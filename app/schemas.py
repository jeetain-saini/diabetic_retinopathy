from typing import List

from pydantic import BaseModel, Field

CLASS_NAMES = ["No DR", "Mild", "Moderate", "Severe", "Proliferative DR"]


class DRClassification(BaseModel):
    """Structured output the LLM must return for a retina image."""

    label: int = Field(..., ge=0, le=4, description="Severity class index: 0=No DR, 1=Mild, 2=Moderate, 3=Severe, 4=Proliferative DR")
    confidence: float = Field(..., ge=0, le=1, description="Model's confidence in the predicted label, 0-1")
    findings: List[str] = Field(default_factory=list, description="Short list of visual findings supporting the classification, e.g. 'microaneurysms', 'hard exudates'")
    explanation: str = Field(..., description="1-3 sentence clinical-style explanation of the reasoning")


class ClassifyResponse(BaseModel):
    label: int
    class_name: str
    confidence: float
    findings: List[str]
    explanation: str
    referral_recommended: bool
