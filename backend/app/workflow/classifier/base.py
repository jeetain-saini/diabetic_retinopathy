"""The classification seam.

Every classifier — the current Gemini multimodal model or a future specialized
retinal CNN (EfficientNet / ConvNeXt / ViT) — implements this one protocol.
Swapping backends is a new class + one env var; no workflow/API changes.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from app.schemas.classification import ClassificationResult


@runtime_checkable
class RetinaClassifier(Protocol):
    name: str
    model_version: str

    async def classify(self, image: bytes, mime_type: str) -> ClassificationResult:
        """Grade a (already compressed) fundus image on the ICDR 0-4 scale."""
        ...
