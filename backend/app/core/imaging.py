"""Image utilities: hashing, validation, and pre-Gemini compression.

Compressing before the model call is the single biggest latency/cost win:
fundus photos are often 3000px+, but the model grades fine at ~1024px.
"""

from __future__ import annotations

import hashlib
import io

from PIL import Image, ImageFilter
import numpy as np


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_image(data: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(data))
    img.load()
    return img


def compress(
    data: bytes,
    max_edge: int = 1024,
    quality: int = 85,
) -> tuple[bytes, str]:
    """Downscale to `max_edge` longest side, re-encode as JPEG.

    Re-encoding also strips EXIF/embedded payloads (a security win). Returns
    (bytes, mime_type).
    """
    img = load_image(data).convert("RGB")
    w, h = img.size
    scale = min(1.0, max_edge / max(w, h))
    if scale < 1.0:
        img = img.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue(), "image/jpeg"


def quality_metrics(data: bytes) -> dict:
    """Compute blur (variance of Laplacian) and illumination from an image.

    Pure numpy/Pillow — no OpenCV dependency. Runs locally so ungradable
    images are rejected *before* any paid model call.
    """
    img = load_image(data).convert("L")
    # Laplacian via a 3x3 convolution kernel; high variance => sharp edges.
    lap = img.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1))
    lap_arr = np.asarray(lap, dtype=np.float64)
    gray = np.asarray(img, dtype=np.float64) / 255.0
    return {
        "blur_variance": float(lap_arr.var()),
        "brightness": float(gray.mean()),
        "contrast": float(gray.std()),
        "width": img.width,
        "height": img.height,
    }
