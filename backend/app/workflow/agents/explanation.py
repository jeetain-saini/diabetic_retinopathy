"""Agent 4 — Clinical Explanation.

Produces a patient/clinician-friendly narrative. Uses Gemini when enabled, with
a deterministic template fallback so the pipeline never hard-fails on a model
error or quota limit.
"""

from __future__ import annotations

import time

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings
from app.core.logging import get_logger
from app.schemas.classification import ClinicalExplanation
from app.workflow.state import WorkflowState

logger = get_logger(__name__)


def _template(state: WorkflowState) -> ClinicalExplanation:
    c = state["classification"]
    findings = state.get("findings", [])
    names = ", ".join(f.name for f in findings) or "no discrete lesions"
    summary = (
        f"Findings are consistent with {c.class_name} diabetic retinopathy "
        f"(confidence {c.confidence:.0%})."
    )
    detail = (
        f"The image was graded as ICDR {c.label} ({c.class_name}). "
        f"Observed: {names}. {c.rationale}".strip()
    )
    return ClinicalExplanation(summary=summary, detail=detail)


async def explanation_agent(state: WorkflowState) -> WorkflowState:
    start = time.perf_counter()
    if not settings.explanation_use_llm:
        explanation = _template(state)
    else:
        try:
            c = state["classification"]
            findings = ", ".join(f.name for f in state.get("findings", [])) or "none"
            llm = ChatGoogleGenerativeAI(
                model=settings.gemini_model, temperature=0.2,
                google_api_key=settings.google_api_key or None,
            ).with_structured_output(ClinicalExplanation)
            prompt = (
                "Write a concise clinical explanation for a diabetic retinopathy "
                f"screening result. Grade: {c.class_name} (ICDR {c.label}), "
                f"confidence {c.confidence:.0%}. Findings: {findings}. "
                "Provide a one-sentence 'summary' and a 2-3 sentence 'detail' "
                "suitable for a referring clinician. Decision-support only."
            )
            explanation = await llm.ainvoke([HumanMessage(content=prompt)])
        except Exception as exc:
            logger.warning("explanation_llm_failed", error=str(exc)) if hasattr(
                logger, "warning") else None
            explanation = _template(state)

    timings = {**state.get("timings", {}), "explanation_ms": (time.perf_counter() - start) * 1000}
    return {**state, "explanation": explanation, "timings": timings}
