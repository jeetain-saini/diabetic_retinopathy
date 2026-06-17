"""Agent 2 — DR Classification.

Delegates to the configured `RetinaClassifier` backend (Gemini today). Image is
compressed first to cut latency/cost. Backend-agnostic by construction.
"""

from __future__ import annotations

import time

from app.core.config import settings
from app.core.imaging import compress
from app.workflow.classifier.registry import get_classifier
from app.workflow.state import WorkflowState


async def classification_agent(state: WorkflowState) -> WorkflowState:
    start = time.perf_counter()
    compressed, mime = compress(
        state["image_bytes"],
        max_edge=settings.image_max_edge,
        quality=settings.image_jpeg_quality,
    )
    classifier = get_classifier()
    result = await classifier.classify(compressed, mime)
    timings = {**state.get("timings", {}), "classification_ms": (time.perf_counter() - start) * 1000}
    return {**state, "classification": result, "timings": timings}
