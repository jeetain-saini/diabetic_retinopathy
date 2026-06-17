"""Local file storage for uploads, thumbnails, and reports.

Layout (under settings.upload_dir):
    uploads/originals/<hash>.<ext>
    uploads/thumbnails/<hash>.jpg
    uploads/reports/<report_id>.pdf

Production swaps this module for an S3/MinIO-backed implementation behind the
same function signatures. Files are content-addressed by SHA-256 so identical
uploads naturally de-duplicate on disk.
"""

from __future__ import annotations

import io
import os
from datetime import datetime, timezone

from PIL import Image

from app.core.config import settings
from app.core.imaging import sha256_hex

ORIGINALS = "originals"
THUMBNAILS = "thumbnails"
REPORTS = "reports"


def _ensure_dirs() -> None:
    for sub in (ORIGINALS, THUMBNAILS, REPORTS):
        os.makedirs(os.path.join(settings.upload_dir, sub), exist_ok=True)


def _ext_for(mime: str) -> str:
    return {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(mime, "jpg")


def save_upload(data: bytes, mime_type: str) -> dict:
    """Persist an original image + thumbnail. Returns storage metadata."""
    _ensure_dirs()
    digest = sha256_hex(data)
    ext = _ext_for(mime_type)

    original_path = os.path.join(settings.upload_dir, ORIGINALS, f"{digest}.{ext}")
    if not os.path.exists(original_path):
        with open(original_path, "wb") as fh:
            fh.write(data)

    thumb_path = os.path.join(settings.upload_dir, THUMBNAILS, f"{digest}.jpg")
    if not os.path.exists(thumb_path):
        try:
            img = Image.open(io.BytesIO(data)).convert("RGB")
            img.thumbnail((settings.thumbnail_size, settings.thumbnail_size), Image.LANCZOS)
            img.save(thumb_path, format="JPEG", quality=82)
        except Exception:
            thumb_path = original_path  # fall back to original if thumb fails

    return {
        "image_hash": digest,
        "image_path": original_path.replace("\\", "/"),
        "thumbnail_path": thumb_path.replace("\\", "/"),
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "file_size": len(data),
    }
