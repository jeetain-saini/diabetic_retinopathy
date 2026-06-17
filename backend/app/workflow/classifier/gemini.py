"""Gemini multimodal classifier backend."""

from __future__ import annotations

import base64
from typing import List

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from app.core.config import settings
from app.domain.clinical import CLASS_NAMES, risk_score
from app.schemas.classification import ClassificationResult

_GRADING_PROMPT = (
    "You are an ophthalmology decision-support assistant grading diabetic "
    "retinopathy (DR) from a fundus photograph on the 5-class ICDR scale: "
    "0=No DR, 1=Mild, 2=Moderate, 3=Severe, 4=Proliferative DR. Inspect for "
    "microaneurysms, hemorrhages, hard/soft exudates, venous beading, IRMA, and "
    "neovascularization. Return a structured grade. Educational/decision-support "
    "only, not a final diagnosis."
)


class _GeminiGrade(BaseModel):
    label: int = Field(ge=0, le=4)
    confidence: float = Field(ge=0, le=1)
    findings: List[str] = Field(default_factory=list)
    rationale: str = ""


class GeminiClassifier:
    name = "gemini"

    def __init__(self) -> None:
        self.model_version = settings.gemini_model
        self._llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            temperature=0,
            google_api_key=settings.google_api_key or None,
        ).with_structured_output(_GeminiGrade)

    async def classify(self, image: bytes, mime_type: str) -> ClassificationResult:
        b64 = base64.b64encode(image).decode("utf-8")
        message = HumanMessage(content=[
            {"type": "text", "text": _GRADING_PROMPT},
            {"type": "image_url", "image_url": f"data:{mime_type};base64,{b64}"},
        ])
        grade: _GeminiGrade = await self._llm.ainvoke([message])
        return ClassificationResult(
            label=grade.label,
            class_name=CLASS_NAMES[grade.label],
            confidence=grade.confidence,
            risk_score=risk_score(grade.label, grade.confidence),
            raw_findings=grade.findings,
            rationale=grade.rationale,
            backend=self.name,
            model_version=self.model_version,
        )
