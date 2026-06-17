"""Agent 1 — Image Quality.

Runs locally (numpy/Pillow): blur, illumination, and validity. Ungradable
images short-circuit the graph *before* any paid model call.
"""

from __future__ import annotations

import time

from app.core.config import settings
from app.core.imaging import quality_metrics
from app.schemas.classification import QualityReport
from app.workflow.state import WorkflowState


def quality_agent(state: WorkflowState) -> WorkflowState:
    start = time.perf_counter()
    flags: list[str] = []
    try:
        m = quality_metrics(state["image_bytes"])
    except Exception as exc:  # not a valid/decodable image
        report = QualityReport(
            is_gradable=False, quality_score=0.0, blur_variance=0.0,
            brightness=0.0, contrast=0.0, flags=["invalid_image"],
            reason=f"Could not decode image: {exc}",
        )
        return _emit(state, report, start)

    if m["blur_variance"] < settings.quality_min_blur_variance:
        flags.append("blurry")
    if m["brightness"] < settings.quality_min_brightness:
        flags.append("underexposed")
    if m["brightness"] > settings.quality_max_brightness:
        flags.append("overexposed")
    if min(m["width"], m["height"]) < 224:
        flags.append("low_resolution")

    # Composite 0-1 quality score.
    blur_norm = min(1.0, m["blur_variance"] / (settings.quality_min_blur_variance * 4))
    illum_norm = 1.0 - abs(m["brightness"] - 0.5) * 2
    quality_score = max(0.0, round(0.6 * blur_norm + 0.4 * max(0.0, illum_norm), 3))

    is_gradable = not ({"blurry", "underexposed", "overexposed", "low_resolution"} & set(flags))
    report = QualityReport(
        is_gradable=is_gradable,
        quality_score=quality_score,
        blur_variance=round(m["blur_variance"], 2),
        brightness=round(m["brightness"], 3),
        contrast=round(m["contrast"], 3),
        flags=flags,
        reason=None if is_gradable else f"Image flagged: {', '.join(flags)}",
    )
    return _emit(state, report, start)


def _emit(state: WorkflowState, report: QualityReport, start: float) -> WorkflowState:
    timings = {**state.get("timings", {}), "quality_ms": (time.perf_counter() - start) * 1000}
    return {**state, "quality": report, "timings": timings}
