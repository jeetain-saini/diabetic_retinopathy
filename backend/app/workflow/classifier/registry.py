"""Backend selection. Add a new classifier here; nothing else changes."""

from __future__ import annotations

from functools import lru_cache

from app.core.config import settings
from app.workflow.classifier.base import RetinaClassifier


@lru_cache
def get_classifier() -> RetinaClassifier:
    backend = settings.classifier_backend
    if backend == "gemini":
        from app.workflow.classifier.gemini import GeminiClassifier

        return GeminiClassifier()
    # Future:
    #   if backend == "onnx":  return OnnxRetinaClassifier(settings.model_path)
    #   if backend == "torch": return TorchRetinaClassifier(settings.model_path)
    raise ValueError(f"Unknown classifier backend: {backend!r}")
