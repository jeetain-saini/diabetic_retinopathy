"""Smoke tests that exercise the workflow without hitting the network.

The classifier is monkeypatched, so these run offline in CI.
"""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from app.schemas.classification import ClassificationResult


def _make_textured_image(size=(512, 512)) -> bytes:
    """A noisy image has high Laplacian variance => passes the quality gate."""
    rng = np.random.default_rng(42)
    arr = rng.integers(40, 200, size=(size[1], size[0], 3), dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr, "RGB").save(buf, format="JPEG", quality=95)
    return buf.getvalue()


def _make_flat_image(color=(30, 30, 30), size=(512, 512)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="JPEG")
    return buf.getvalue()


class _FakeClassifier:
    name = "fake"
    model_version = "test"

    async def classify(self, image: bytes, mime_type: str) -> ClassificationResult:
        return ClassificationResult(
            label=2, class_name="Moderate", confidence=0.8, risk_score=50,
            raw_findings=["microaneurysms", "hard exudates"],
            rationale="test rationale", backend="fake", model_version="test",
        )


@pytest.mark.asyncio
async def test_gradable_scan_produces_full_report(monkeypatch):
    from app.workflow import graph
    from app.workflow.agents import classification

    # Patch the symbol where it is used, and skip the LLM explanation call.
    monkeypatch.setattr(classification, "get_classifier", lambda: _FakeClassifier())
    monkeypatch.setattr("app.core.config.settings.explanation_use_llm", False, raising=False)

    report = await graph.analyze(_make_textured_image(), "image/jpeg")

    assert report.label == 2
    assert report.class_name == "Moderate"
    assert report.referral_recommended is True
    assert {f.name for f in report.findings} >= {"microaneurysms", "hard exudates"}
    assert report.recommendation.urgency == "soon"
    assert report.quality.is_gradable is True


@pytest.mark.asyncio
async def test_flat_image_is_ungradable():
    from app.workflow import graph

    # A flat, single-color image has ~zero Laplacian variance => ungradable.
    report = await graph.analyze(_make_flat_image(), "image/jpeg")
    assert report.class_name == "Ungradable"
    assert report.quality.is_gradable is False
