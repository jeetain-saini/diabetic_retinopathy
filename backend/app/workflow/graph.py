"""The multi-agent LangGraph DAG.

    quality ──(gradable?)──> classification ─> findings ─> explanation
                  │                                              │
                  └────(ungradable)──────────────┐              ▼
                                                  └──────────> recommendation ─> report ─> END

Compiled once at import; invoked per scan by the service layer.
"""

from __future__ import annotations

import time

from langgraph.graph import END, StateGraph

from app.core.imaging import sha256_hex
from app.schemas.classification import ClassifyResponse, ScanReport
from app.workflow.agents.classification import classification_agent
from app.workflow.agents.explanation import explanation_agent
from app.workflow.agents.findings import findings_agent
from app.workflow.agents.quality import quality_agent
from app.workflow.agents.recommendation import recommendation_agent
from app.workflow.agents.report import report_agent
from app.workflow.state import WorkflowState


def _route_after_quality(state: WorkflowState) -> str:
    # Node names are distinct from state keys (langgraph requirement).
    return "dr_classification" if state["quality"].is_gradable else "report_builder"


def build_graph():
    g = StateGraph(WorkflowState)
    g.add_node("image_quality", quality_agent)
    g.add_node("dr_classification", classification_agent)
    g.add_node("findings_extraction", findings_agent)
    g.add_node("clinical_explanation", explanation_agent)
    g.add_node("recommendation_engine", recommendation_agent)
    g.add_node("report_builder", report_agent)

    g.set_entry_point("image_quality")
    g.add_conditional_edges("image_quality", _route_after_quality,
                            {"dr_classification": "dr_classification", "report_builder": "report_builder"})
    g.add_edge("dr_classification", "findings_extraction")
    g.add_edge("findings_extraction", "clinical_explanation")
    g.add_edge("clinical_explanation", "recommendation_engine")
    g.add_edge("recommendation_engine", "report_builder")
    g.add_edge("report_builder", END)
    return g.compile()


_graph = build_graph()


async def analyze(image_bytes: bytes, mime_type: str) -> ScanReport:
    """Run the full workflow and return the structured report."""
    start = time.perf_counter()
    final: WorkflowState = await _graph.ainvoke({
        "image_bytes": image_bytes,
        "mime_type": mime_type,
        "image_sha256": sha256_hex(image_bytes),
        "timings": {},
    })
    report = final["report"]
    report.processing_ms = int((time.perf_counter() - start) * 1000)
    return report


async def analyze_compat(image_bytes: bytes, mime_type: str) -> ClassifyResponse:
    """Backward-compatible response for the legacy /classify endpoint."""
    report = await analyze(image_bytes, mime_type)
    return ClassifyResponse(
        label=report.label,
        class_name=report.class_name,
        confidence=report.confidence,
        findings=[f.name for f in report.findings],
        explanation=report.explanation.detail,
        referral_recommended=report.referral_recommended,
        risk_score=report.risk_score,
        quality=report.quality,
        recommendation=report.recommendation,
        processing_ms=report.processing_ms,
        classifier_backend=report.classifier_backend,
    )
