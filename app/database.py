"""Database session management with seamless SQLite fallback."""
import os
import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine, event, text
from app.config import settings

logger = logging.getLogger("moodmentor.database")

Base = declarative_base()


def get_sync_url(async_url: str) -> str:
    """Derive sync SQLAlchemy URL from an async driver URL."""
    if async_url.startswith("postgresql+asyncpg://"):
        return async_url.replace("postgresql+asyncpg://", "postgresql://", 1)
    if async_url.startswith("sqlite+aiosqlite:///"):
        return async_url.replace("sqlite+aiosqlite:///", "sqlite:///", 1)
    return async_url


# Determine primary vs fallback database URL
ACTIVE_DATABASE_URL = settings.DATABASE_URL
USE_SQLITE_FALLBACK = False

# Quick probe of PostgreSQL connectivity if configured
if "postgresql" in ACTIVE_DATABASE_URL:
    try:
        sync_probe_url = get_sync_url(ACTIVE_DATABASE_URL)
        probe_engine = create_engine(sync_probe_url, connect_args={"connect_timeout": 1})
        with probe_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        probe_engine.dispose()
        logger.info("Successfully connected to primary PostgreSQL database.")
    except Exception as exc:
        logger.warning(
            "Primary PostgreSQL unreachable (%s). Activating automatic SQLite fallback for local test/dev run.",
            exc,
        )
        ACTIVE_DATABASE_URL = settings.FALLBACK_SQLITE_URL
        USE_SQLITE_FALLBACK = True

# Async engine setup
is_sqlite = "sqlite" in ACTIVE_DATABASE_URL
connect_args = {"check_same_thread": False} if is_sqlite else {}

async_engine = create_async_engine(
    ACTIVE_DATABASE_URL,
    echo=settings.DEBUG,
    connect_args=connect_args,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

# Sync engine setup for Alembic migrations and utility scripts
SYNC_DATABASE_URL = get_sync_url(ACTIVE_DATABASE_URL)
sync_engine = create_engine(
    SYNC_DATABASE_URL,
    echo=settings.DEBUG,
    connect_args=connect_args,
    future=True,
)

SessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False,
)

# Enable foreign keys for SQLite
if is_sqlite:
    @event.listens_for(sync_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for async database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database tables asynchronously if they do not exist."""
    async with async_engine.begin() as conn:
        if is_sqlite:
            await conn.execute(text("PRAGMA foreign_keys=ON"))
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized successfully (Engine: %s).", "SQLite" if is_sqlite else "PostgreSQL")
