"""FastAPI application factory.

Wires middleware (CORS, request tracing + timing), the Phase 2 REST API at /api,
the versioned v1 router, the legacy /classify endpoint, static uploads, and the
prototype UI.
"""

from __future__ import annotations

import mimetypes
import os
import time
import uuid

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.routes.router import api_router as rest_router
from app.api.v1.router import api_router as v1_router
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logging import configure_logging, get_logger
from app.core.ratelimit import limiter, rate_limit_handler
from app.schemas.classification import ClassifyResponse
from app.workflow.graph import analyze_compat

configure_logging(settings.debug)
logger = get_logger("retinaiq.api")


def create_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.app_name} — Diabetic Retinopathy Analysis Platform",
        version="2.0.0",
        description="Enterprise DR screening API (persistence + multi-agent LangGraph).",
    )

    # Rate limiting (slowapi)
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
    app.add_middleware(SlowAPIMiddleware)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time-Ms"],
    )

    @app.middleware("http")
    async def observability(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = request_id
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001
            if hasattr(logger, "exception"):
                logger.exception("unhandled_error", path=request.url.path, request_id=request_id)
            return JSONResponse(status_code=500, content={"detail": "Internal server error",
                                                          "request_id": request_id})
        elapsed_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.1f}"
        if hasattr(logger, "info"):
            logger.info("request", method=request.method, path=request.url.path,
                        status=response.status_code, ms=round(elapsed_ms, 1), request_id=request_id)
        return response

    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    # Phase 2 REST API + versioned router
    app.include_router(rest_router, prefix="/api")
    app.include_router(v1_router, prefix=settings.api_v1_prefix)

    # --- Backward-compatible legacy endpoint ---
    @app.post("/classify", response_model=ClassifyResponse, tags=["legacy"])
    async def classify(file: UploadFile = File(...)) -> ClassifyResponse:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Uploaded file must be an image.")
        data = await file.read()
        mime = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "image/jpeg"
        try:
            return await analyze_compat(data, mime)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=502, detail=f"Classification failed: {exc}")

    @app.get("/", tags=["system"])
    async def root() -> dict:
        return {"app": settings.app_name, "docs": "/docs", "api": "/api"}

    # Serve uploaded images/thumbnails.
    os.makedirs(settings.upload_dir, exist_ok=True)
    app.mount(f"/{settings.upload_dir}", StaticFiles(directory=settings.upload_dir), name="uploads")

    # Legacy prototype UI.
    static_dir = os.path.join(os.path.dirname(__file__), "..", "..", "static")
    if os.path.isdir(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir, html=True), name="static")

    return app


app = create_app()
