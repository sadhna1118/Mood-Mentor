"""Authentication, token rotation, consent management, and Right-to-be-Forgotten tests."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    payload = {
        "email": "newuser@moodmentor.ai",
        "full_name": "New User",
        "password": "ValidStrongPassword@2026!",
        "consent_given": True,
        "consent_version": "1.0",
    }
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == payload["email"].lower()
    assert data["full_name"] == payload["full_name"]
    assert data["consent_given"] is True
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, registered_user):
    payload = {
        "email": registered_user["email"],
        "full_name": "Duplicate User",
        "password": "AnotherValidPassword@2026!",
        "consent_given": True,
        "consent_version": "1.0",
    }
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_register_weak_password_rejected(client: AsyncClient):
    payload = {
        "email": "weak@moodmentor.ai",
        "full_name": "Weak Pass User",
        "password": "short",
        "consent_given": True,
        "consent_version": "1.0",
    }
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_without_consent_rejected(client: AsyncClient):
    payload = {
        "email": "noconsent@moodmentor.ai",
        "full_name": "No Consent User",
        "password": "ValidStrongPassword@2026!",
        "consent_given": False,
        "consent_version": "1.0",
    }
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, registered_user):
    login_payload = {
        "email": registered_user["email"],
        "password": registered_user["password"],
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient, registered_user):
    login_payload = {
        "email": registered_user["email"],
        "password": "WrongPassword@999!",
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_token_refresh_rotation(client: AsyncClient, registered_user):
    refresh_payload = {"refresh_token": registered_user["refresh_token"]}
    response = await client.post("/api/v1/auth/refresh", json=refresh_payload)
    assert response.status_code == 200
    new_tokens = response.json()
    assert "access_token" in new_tokens
    assert "refresh_token" in new_tokens

    # Verify old refresh token is revoked
    old_refresh_resp = await client.post("/api/v1/auth/refresh", json=refresh_payload)
    assert old_refresh_resp.status_code == 401


@pytest.mark.asyncio
async def test_logout_revokes_token(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    # 1. Access protected route
    res = await client.get("/api/v1/user/consent", headers=headers)
    assert res.status_code == 200

    # 2. Logout
    logout_res = await client.post("/api/v1/auth/logout", headers=headers)
    assert logout_res.status_code == 200

    # 3. Subsequent call should be denied (401)
    revoked_res = await client.get("/api/v1/user/consent", headers=headers)
    assert revoked_res.status_code == 401


@pytest.mark.asyncio
async def test_consent_opt_out_and_in(client: AsyncClient, registered_user):
    headers = registered_user["headers"]

    # Opt out
    opt_out_resp = await client.put(
        "/api/v1/user/consent",
        headers=headers,
        json={"consent_given": False, "consent_version": "1.1"},
    )
    assert opt_out_resp.status_code == 200
    assert opt_out_resp.json()["consent_given"] is False

    # Check status
    status_resp = await client.get("/api/v1/user/consent", headers=headers)
    assert status_resp.json()["consent_given"] is False

    # Opt back in
    opt_in_resp = await client.put(
        "/api/v1/user/consent",
        headers=headers,
        json={"consent_given": True, "consent_version": "1.2"},
    )
    assert opt_in_resp.status_code == 200
    assert opt_in_resp.json()["consent_given"] is True


@pytest.mark.asyncio
async def test_right_to_be_forgotten_data_purge(client: AsyncClient, registered_user):
    headers = registered_user["headers"]

    # 1. Analyze reflection to create records
    await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": "A meaningful reflection entry.", "store_history": True},
    )

    # 2. Check history has 1 record
    hist_before = await client.get("/api/v1/history", headers=headers)
    assert hist_before.json()["total_count"] >= 1

    # 3. Trigger Right-to-be-Forgotten purge
    purge_resp = await client.delete("/api/v1/user/data?delete_account=false", headers=headers)
    assert purge_resp.status_code == 200
    assert purge_resp.json()["status"] == "success"

    # 4. Verify history is empty
    hist_after = await client.get("/api/v1/history", headers=headers)
    assert hist_after.json()["total_count"] == 0
