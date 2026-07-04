import pytest

pytestmark = pytest.mark.asyncio


async def test_register_returns_user_and_tokens(client):
    resp = await client.post("/auth/register", json={"email": "alice@example.com", "password": "hunter22"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == "alice@example.com"
    assert body["tokens"]["access_token"]
    assert body["tokens"]["refresh_token"]


async def test_register_rejects_duplicate_email(client):
    await client.post("/auth/register", json={"email": "bob@example.com", "password": "hunter22"})
    resp = await client.post("/auth/register", json={"email": "bob@example.com", "password": "hunter22"})
    assert resp.status_code == 409


async def test_register_rejects_short_password(client):
    resp = await client.post("/auth/register", json={"email": "short@example.com", "password": "abc"})
    assert resp.status_code == 422


async def test_login_succeeds_with_correct_credentials(client):
    await client.post("/auth/register", json={"email": "carol@example.com", "password": "correcthorse"})
    resp = await client.post("/auth/login", json={"email": "carol@example.com", "password": "correcthorse"})
    assert resp.status_code == 200
    assert resp.json()["user"]["email"] == "carol@example.com"


async def test_login_rejects_wrong_password(client):
    await client.post("/auth/register", json={"email": "dave@example.com", "password": "correcthorse"})
    resp = await client.post("/auth/login", json={"email": "dave@example.com", "password": "wrongpassword"})
    assert resp.status_code == 401


async def test_login_rejects_unknown_email(client):
    resp = await client.post("/auth/login", json={"email": "ghost@example.com", "password": "whatever1"})
    assert resp.status_code == 401


async def test_me_requires_bearer_token(client):
    resp = await client.get("/auth/me")
    assert resp.status_code == 401


async def test_me_returns_current_user_with_valid_token(client):
    register = await client.post("/auth/register", json={"email": "erin@example.com", "password": "hunter22"})
    access_token = register.json()["tokens"]["access_token"]

    resp = await client.get("/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "erin@example.com"


async def test_refresh_rotates_token_and_old_one_becomes_invalid(client):
    register = await client.post("/auth/register", json={"email": "frank@example.com", "password": "hunter22"})
    old_refresh = register.json()["tokens"]["refresh_token"]

    resp = await client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert resp.status_code == 200
    new_refresh = resp.json()["refresh_token"]
    assert new_refresh != old_refresh

    replay = await client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert replay.status_code == 401


async def test_refresh_rejects_garbage_token(client):
    resp = await client.post("/auth/refresh", json={"refresh_token": "not-a-real-token"})
    assert resp.status_code == 401


async def test_logout_revokes_refresh_token(client):
    register = await client.post("/auth/register", json={"email": "grace@example.com", "password": "hunter22"})
    refresh_token = register.json()["tokens"]["refresh_token"]

    logout = await client.post("/auth/logout", json={"refresh_token": refresh_token})
    assert logout.status_code == 204

    resp = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 401
