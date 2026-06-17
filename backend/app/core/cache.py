"""Cache abstraction: Redis when REDIS_URL is set, else in-process TTL.

The dashboard analytics endpoint uses this. Production points REDIS_URL at a
real Redis; local dev transparently uses an in-memory fallback.
"""

from __future__ import annotations

import json
import time
from typing import Any, Optional

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("retinaiq.cache")


class _InProcessCache:
    def __init__(self) -> None:
        self._store: dict[str, tuple[float, Any]] = {}

    async def get(self, key: str) -> Optional[Any]:
        item = self._store.get(key)
        if not item:
            return None
        expires, value = item
        if expires < time.time():
            self._store.pop(key, None)
            return None
        return value

    async def set(self, key: str, value: Any, ttl: int) -> None:
        self._store[key] = (time.time() + ttl, value)

    async def delete_prefix(self, prefix: str) -> None:
        for k in [k for k in self._store if k.startswith(prefix)]:
            self._store.pop(k, None)


class _RedisCache:
    def __init__(self, url: str) -> None:
        import redis.asyncio as redis

        self._redis = redis.from_url(url, decode_responses=True)

    async def get(self, key: str) -> Optional[Any]:
        raw = await self._redis.get(key)
        return json.loads(raw) if raw else None

    async def set(self, key: str, value: Any, ttl: int) -> None:
        await self._redis.set(key, json.dumps(value, default=str), ex=ttl)

    async def delete_prefix(self, prefix: str) -> None:
        async for key in self._redis.scan_iter(match=f"{prefix}*"):
            await self._redis.delete(key)


_cache: Optional[Any] = None


def get_cache():
    global _cache
    if _cache is None:
        if settings.redis_url:
            try:
                _cache = _RedisCache(settings.redis_url)
                logger.info("cache_backend", backend="redis") if hasattr(logger, "info") else None
            except Exception as exc:  # noqa: BLE001
                logger.warning("redis_unavailable_fallback", error=str(exc)) if hasattr(logger, "warning") else None
                _cache = _InProcessCache()
        else:
            _cache = _InProcessCache()
    return _cache
