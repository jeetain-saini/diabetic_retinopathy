"""Scan analysis endpoints.

Phase 1: synchronous structured analysis (no persistence yet). Phase 2 adds
upload-to-object-store, DB persistence, async job queue (202 + status polling).
"""

from __future__ import annotations

import mimetypes

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings
from app.schemas.classification import ScanReport
from app.workflow.graph import analyze

router = APIRouter(prefix="/scans", tags=["scans"])


async def _read_validated_image(file: UploadFile) -> tuple[bytes, str]:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")
    data = await file.read()
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Image exceeds maximum allowed size.")
    if not data:
        raise HTTPException(status_code=400, detail="Empty file.")
    mime = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "image/jpeg"
    return data, mime


@router.post("/analyze", response_model=ScanReport)
async def analyze_scan(file: UploadFile = File(...)) -> ScanReport:
    """Run the full 6-agent workflow and return the structured report."""
    data, mime = await _read_validated_image(file)
    try:
        return await analyze(data, mime)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Analysis failed: {exc}")
