"""Auth, RBAC, refresh-token, and rate-limit tests."""

from __future__ import annotations

import pytest

from tests.conftest import auth_header, login


@pytest.mark.asyncio
async def test_login_success_and_me(client):
    tokens = await login(client, "admin@retinaiq.com", "Admin@12345")
    assert tokens["access_token"] and tokens["refresh_token"]
    assert tokens["token_type"] == "bearer"

    me = await client.get("/api/auth/me", headers=auth_header(tokens["access_token"]))
    assert me.status_code == 200
    assert me.json()["role"] == "admin"
    assert "manage_users" in me.json()["permissions"]


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    r = await client.post("/api/auth/login", json={"email": "admin@retinaiq.com", "password": "nope"})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated_is_401(client):
    r = await client.get("/api/analytics/dashboard")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_rbac_technician_forbidden(client):
    tokens = await login(client, "tech@retinaiq.com", "Tech@12345")
    h = auth_header(tokens["access_token"])
    assert (await client.get("/api/analytics/dashboard", headers=h)).status_code == 403
    assert (await client.get("/api/admin/security-metrics", headers=h)).status_code == 403
    assert (await client.get("/api/users", headers=h)).status_code == 403


@pytest.mark.asyncio
async def test_rbac_doctor_allowed_analytics_denied_users(client):
    tokens = await login(client, "doctor@retinaiq.com", "Doctor@12345")
    h = auth_header(tokens["access_token"])
    assert (await client.get("/api/analytics/dashboard", headers=h)).status_code == 200
    assert (await client.get("/api/users", headers=h)).status_code == 403


@pytest.mark.asyncio
async def test_refresh_rotation_revokes_old(client):
    tokens = await login(client, "admin@retinaiq.com", "Admin@12345")
    old_refresh = tokens["refresh_token"]

    r1 = await client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert r1.status_code == 200
    new_refresh = r1.json()["refresh_token"]
    assert new_refresh != old_refresh

    # Reusing the rotated-out refresh token must fail.
    r2 = await client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert r2.status_code == 401


@pytest.mark.asyncio
async def test_admin_can_manage_users(client):
    tokens = await login(client, "admin@retinaiq.com", "Admin@12345")
    h = auth_header(tokens["access_token"])
    created = await client.post("/api/users", headers=h, json={
        "email": "newtech@retinaiq.com", "full_name": "New Tech",
        "role": "technician", "password": "Newpass@123",
    })
    assert created.status_code == 201
    # Duplicate email -> 409
    dup = await client.post("/api/users", headers=h, json={
        "email": "newtech@retinaiq.com", "full_name": "Dup",
        "role": "technician", "password": "Newpass@123",
    })
    assert dup.status_code == 409


@pytest.mark.asyncio
async def test_rate_limit_on_login(client):
    from app.core.ratelimit import limiter

    limiter.enabled = True
    try:
        codes = []
        for _ in range(8):
            r = await client.post("/api/auth/login",
                                  json={"email": "admin@retinaiq.com", "password": "Admin@12345"})
            codes.append(r.status_code)
        assert 429 in codes  # the 5/minute limit must trip
    finally:
        limiter.enabled = False
