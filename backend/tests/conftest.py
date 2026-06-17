"""Test fixtures: isolated SQLite DB, seeded users, httpx client."""

from __future__ import annotations

import os

# Point the app at a throwaway DB *before* importing it.
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_retinaiq.db"
os.environ["ENVIRONMENT"] = "local"

import httpx
import pytest
import pytest_asyncio

for _f in ("test_retinaiq.db",):
    try:
        os.remove(_f)
    except OSError:
        pass

from app.core.database import get_engine, get_sessionmaker  # noqa: E402
from app.core.ratelimit import limiter  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base  # noqa: E402
from app.models.user import User  # noqa: E402

# Disable rate limiting for most tests; the rate-limit test re-enables it.
limiter.enabled = False

DEMO = [
    ("admin@retinaiq.com", "admin", "Admin@12345"),
    ("doctor@retinaiq.com", "doctor", "Doctor@12345"),
    ("tech@retinaiq.com", "technician", "Tech@12345"),
]


@pytest_asyncio.fixture(scope="session", autouse=True)
async def _setup_db():
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    sm = get_sessionmaker()
    async with sm() as session:
        for email, role, pw in DEMO:
            session.add(User(email=email, full_name=role.title(), role=role,
                             is_active=True, hashed_password=hash_password(pw)))
        await session.commit()
    yield
    await engine.dispose()


@pytest_asyncio.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def login(client: httpx.AsyncClient, email: str, password: str) -> dict:
    r = await client.post("/api/auth/login", json={"email": email, "password": password})
    return r.json()


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
