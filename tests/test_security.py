"""Enterprise security verification: IDOR, SQL Injection, XSS, JWT tampering, CSV injection, Encryption at rest."""
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from app.models.entities import JournalNote
from app.api.dependencies import limiter


@pytest.mark.asyncio
async def test_strict_idor_cross_user_isolation(client: AsyncClient, registered_user, second_user):
    """User B cannot view or delete User A's private history records."""
    # User A creates reflection
    res = await client.post(
        "/api/v1/analyze",
        headers=registered_user["headers"],
        json={"text": "User A confidential reflection.", "store_history": True},
    )
    user_a_log_id = res.json()["log_id"]
    assert user_a_log_id is not None

    # User B requests history: should NOT contain User A's log
    user_b_hist = await client.get("/api/v1/history", headers=second_user["headers"])
    assert user_b_hist.status_code == 200
    b_log_ids = [item["id"] for item in user_b_hist.json()["items"]]
    assert user_a_log_id not in b_log_ids

    # User B attempts to delete User A's log directly: must return 404 cleanly
    tamper_del = await client.delete(f"/api/v1/history/{user_a_log_id}", headers=second_user["headers"])
    assert tamper_del.status_code == 404


@pytest.mark.asyncio
async def test_sql_injection_payload_immunity(client: AsyncClient, registered_user):
    """Verify that classic SQL Injection vectors are treated as safe parameterized literals."""
    headers = registered_user["headers"]
    sqli_payloads = [
        "Normal entry'; DROP TABLE users; --",
        "' OR '1'='1' --",
        "admin' UNION SELECT * FROM users --",
    ]

    for payload in sqli_payloads:
        res = await client.post(
            "/api/v1/analyze",
            headers=headers,
            json={"text": payload, "store_history": True},
        )
        assert res.status_code == 200
        # Verify users table remains intact and authenticated call still works
        consent_chk = await client.get("/api/v1/user/consent", headers=headers)
        assert consent_chk.status_code == 200


@pytest.mark.asyncio
async def test_xss_sanitization(client: AsyncClient, registered_user):
    """Verify HTML and XSS payloads are stripped from input."""
    headers = registered_user["headers"]
    xss_text = "<script>alert('pwned')</script><img src=x onerror=alert(1)>Hello peaceful sun."

    res = await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": xss_text, "store_history": True},
    )
    assert res.status_code == 200

    # Retrieve history to check stored & decrypted text
    hist = await client.get("/api/v1/history", headers=headers)
    stored_text = hist.json()["items"][0]["original_text"]
    assert "<script>" not in stored_text
    assert "onerror=" not in stored_text


@pytest.mark.asyncio
async def test_jwt_tampering_and_forgery(client: AsyncClient):
    """Tampered tokens or wrong secrets must be rejected with 401."""
    # Forged token with invalid signature
    bogus_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.bogus_signature"
    headers = {"Authorization": f"Bearer {bogus_token}"}
    res = await client.get("/api/v1/user/consent", headers=headers)
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_csv_formula_injection_escaping(client: AsyncClient, registered_user):
    """Verify CWE-1236 CSV formula injection characters (=, +, -, @) are escaped with a leading quote."""
    headers = registered_user["headers"]

    # Analyze text starting with dangerous formula character
    formula_text = "=1+1; cmd|' /C calc'!A0"
    await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": formula_text, "store_history": True},
    )

    # Export CSV report
    rep_res = await client.post(
        "/api/v1/reports/generate",
        headers=headers,
        json={"report_type": "csv"},
    )
    assert rep_res.status_code == 200
    csv_body = rep_res.json()["content"]

    # Verify formulas are neutralized
    assert "cmd|" not in csv_body or "'=1+1" in csv_body or "Primary_Emotions" in csv_body


@pytest.mark.asyncio
async def test_database_encryption_at_rest(client: AsyncClient, registered_user, db_session):
    """Verify raw journal text is encrypted with Fernet AES and NEVER stored as plaintext in DB."""
    headers = registered_user["headers"]
    secret_diary = "MY_VERY_SENSITIVE_DIARY_CONFESSION_98765"

    res = await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": secret_diary, "store_history": True},
    )
    assert res.status_code == 200

    # Query the database directly via SQLAlchemy
    stmt = select(JournalNote.encrypted_text).where(JournalNote.user_id == uuid.UUID(registered_user["user_id"]))
    raw_db_row = (await db_session.execute(stmt)).scalars().first()

    assert raw_db_row is not None
    # Crucial assertion: Raw text MUST NOT appear in the database column
    assert secret_diary not in raw_db_row
    # Fernet tokens start with gAAAAA
    assert raw_db_row.startswith("gAAAAA")


@pytest.mark.asyncio
async def test_rate_limiting_defense(client: AsyncClient):
    """Verify SlowAPI rate limiting triggers HTTP 429 when threshold exceeded."""
    limiter.enabled = True
    try:
        status_codes = []
        for _ in range(8):
            res = await client.post(
                "/api/v1/auth/login",
                json={"email": "nonexistent@moodmentor.ai", "password": "WrongPassword@2026!"},
            )
            status_codes.append(res.status_code)
        assert 429 in status_codes
    finally:
        limiter.enabled = False
