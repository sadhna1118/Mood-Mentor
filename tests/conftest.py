"""Pytest configuration and async fixtures for MoodMentor test suite."""
import os
import sys
import uuid
import pytest
import pytest_asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text

# Ensure root directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import settings
from app.database import Base, get_async_db
from app.main import app
from app.ml.emotion_engine import emotion_engine
from app.api.dependencies import limiter

# Use an isolated SQLite async test database for unit/integration tests
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_async_engine = create_async_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    future=True,
)

TestAsyncSessionLocal = async_sessionmaker(
    bind=test_async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_environment():
    """Initialize database schema and emotion engine singleton once for test session."""
    emotion_engine.load()
    limiter.enabled = False
    async with test_async_engine.begin() as conn:
        await conn.execute(text("PRAGMA foreign_keys=ON"))
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_async_engine.dispose()
    limiter.enabled = True


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide transactional async database session."""
    async with TestAsyncSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """HTTPX async client overriding the database dependency."""
    async def override_get_async_db():
        yield db_session

    app.dependency_overrides[get_async_db] = override_get_async_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def registered_user(client: AsyncClient):
    """Register and return credentials for a primary test user."""
    user_payload = {
        "email": f"user_{uuid.uuid4().hex[:8]}@moodmentor.ai",
        "full_name": "Test User Alpha",
        "password": "SecureTestPassword@2026!",
        "consent_given": True,
        "consent_version": "1.0",
    }
    reg_resp = await client.post("/api/v1/auth/register", json=user_payload)
    assert reg_resp.status_code == 201

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": user_payload["email"], "password": user_payload["password"]},
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()

    return {
        "email": user_payload["email"],
        "password": user_payload["password"],
        "user_id": reg_resp.json()["id"],
        "access_token": token_data["access_token"],
        "refresh_token": token_data["refresh_token"],
        "headers": {"Authorization": f"Bearer {token_data['access_token']}"},
    }


@pytest_asyncio.fixture
async def second_user(client: AsyncClient):
    """Register and return credentials for a secondary test user (for IDOR verification)."""
    user_payload = {
        "email": f"user2_{uuid.uuid4().hex[:8]}@moodmentor.ai",
        "full_name": "Test User Beta",
        "password": "SecondSecurePassword@2026!",
        "consent_given": True,
        "consent_version": "1.0",
    }
    reg_resp = await client.post("/api/v1/auth/register", json=user_payload)
    assert reg_resp.status_code == 201

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": user_payload["email"], "password": user_payload["password"]},
    )
    token_data = login_resp.json()

    return {
        "email": user_payload["email"],
        "password": user_payload["password"],
        "user_id": reg_resp.json()["id"],
        "access_token": token_data["access_token"],
        "refresh_token": token_data["refresh_token"],
        "headers": {"Authorization": f"Bearer {token_data['access_token']}"},
    }
