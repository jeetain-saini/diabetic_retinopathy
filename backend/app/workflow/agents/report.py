"""Agent 6 — Report Generation.

Assembles the structured `ScanReport` from all upstream agent outputs. Handles
the ungradable short-circuit path (no classification was produced).
"""

from __future__ import annotations

from app.domain.clinical import CLASS_NAMES
from app.schemas.classification import (
    ClinicalExplanation,
    Recommendation,
    ScanReport,
)
from app.workflow.state import WorkflowState


def report_agent(state: WorkflowState) -> WorkflowState:
    quality = state["quality"]
    timings = state.get("timings", {})
    processing_ms = int(sum(timings.values()))

    classification = state.get("classification")
    if classification is None:
        # Ungradable path — return a safe, explicit report with no grade.
        report = ScanReport(
            label=0, class_name="Ungradable", confidence=0.0, risk_score=0.0,
            referral_recommended=True, quality=quality, findings=[],
            explanation=ClinicalExplanation(
                summary="Image quality insufficient for automated grading.",
                detail=quality.reason or "Please re-capture a clearer fundus image.",
            ),
            recommendation=Recommendation(
                referral_recommended=True, urgency="soon",
                follow_up_interval="re-image", actions=["Re-capture image and resubmit."],
            ),
            classifier_backend="n/a", model_version="n/a", processing_ms=processing_ms,
        )
        return {**state, "report": report}

    report = ScanReport(
        label=classification.label,
        class_name=CLASS_NAMES[classification.label],
        confidence=classification.confidence,
        risk_score=classification.risk_score,
        referral_recommended=state["recommendation"].referral_recommended,
        quality=quality,
        findings=state.get("findings", []),
        explanation=state["explanation"],
        recommendation=state["recommendation"],
        classifier_backend=classification.backend,
        model_version=classification.model_version,
        processing_ms=processing_ms,
    )
    return {**state, "report": report}
