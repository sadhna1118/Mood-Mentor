"""MoodMentor main FastAPI application."""
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text

from app.config import settings
from app.database import init_db, async_engine, is_sqlite
from app.ml.emotion_engine import emotion_engine
from app.security.middleware import SecurityHeadersMiddleware, MaxBodySizeMiddleware
from app.api.dependencies import limiter
from app.api.v1 import api_router

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("moodmentor.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warm singleton lifecycle management and database verification."""
    logger.info("Starting MoodMentor Application (%s environment)...", settings.APP_ENV)
    
    # 1. Initialize DB schema
    try:
        await init_db()
        logger.info("Database schema initialized successfully.")
    except Exception as exc:
        logger.error("Failed to initialize database: %s", exc)

    # 2. Warm up EmotionEngine singleton
    logger.info("Loading warm singleton Emotion Engine...")
    emotion_engine.load()
    logger.info("Emotion Engine warm and ready. Active mode: %s", emotion_engine.engine_mode)

    yield

    logger.info("Shutting down MoodMentor Application...")
    await async_engine.dispose()
    logger.info("Database connections disposed cleanly.")


app = FastAPI(
    title="MoodMentor Emotional-Tone Analytics & Wellness Recommender API",
    description=(
        "Production-grade REST API providing real-time multi-label emotion prediction, "
        "VADER baseline polarity scoring, Stage-1 Crisis Safety Guardrails, "
        "and contextual non-diagnostic wellness recommendations."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# SlowAPI rate limiter state
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Custom rate limit handler with actionable guidance and recovery hints."""
    logger.warning("Rate limit exceeded for IP %s on %s", request.client.host if request.client else "unknown", request.url.path)
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "error": "Rate Limit Exceeded",
            "message": "Too many requests. Please wait a moment before trying again.",
            "retry_after_seconds": 60,
        },
    )


# Middlewares (Executed in reverse order of addition)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(MaxBodySizeMiddleware, max_bytes=settings.MAX_UPLOAD_SIZE_BYTES)

# CORS Middleware with strict origin list
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Mount API v1 router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["System Information"])
async def root():
    return {
        "service": "MoodMentor API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "status": "operational",
    }


@app.get("/health", tags=["System Information"])
async def health_check():
    """Real-time system health and connectivity check."""
    db_status = "healthy"
    try:
        async with async_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        logger.error("Health check database probe failed: %s", exc)
        db_status = f"unhealthy: {exc}"

    return {
        "status": "healthy" if "unhealthy" not in db_status else "degraded",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": db_status,
        "database_type": "SQLite (dev/test fallback)" if is_sqlite else "PostgreSQL",
        "engine_mode": emotion_engine.engine_mode,
        "disclaimer": "Probabilistic emotional-tone signals for wellness reflection. Non-diagnostic.",
    }
