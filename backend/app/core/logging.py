"""Structured JSON logging + request-id binding (structlog).

Falls back to stdlib logging if structlog is unavailable so the app never
fails to boot over an observability dependency.
"""

from __future__ import annotations

import logging
import sys

try:
    import structlog

    _HAS_STRUCTLOG = True
except Exception:  # pragma: no cover - optional dependency
    _HAS_STRUCTLOG = False


def configure_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO

    if not _HAS_STRUCTLOG:
        logging.basicConfig(level=level, stream=sys.stdout,
                            format="%(asctime)s %(levelname)s %(name)s %(message)s")
        return

    logging.basicConfig(level=level, stream=sys.stdout, format="%(message)s")
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(level),
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "retinaiq"):
    if _HAS_STRUCTLOG:
        return structlog.get_logger(name)
    return logging.getLogger(name)
