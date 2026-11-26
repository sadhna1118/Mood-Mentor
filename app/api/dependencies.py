"""FastAPI dependencies: Database sessions, JWT authentication, and SlowAPI rate limiter."""
import logging
import uuid
from typing import AsyncGenerator, Optional
from datetime import datetime, timezone
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_async_db
from app.models.entities import User, RevokedToken, AuditLog
from app.security.tokens import decode_token

logger = logging.getLogger("moodmentor.api.dependencies")

# Rate limiter instance
limiter = Limiter(key_func=get_remote_address)

# HTTP Bearer token extractor
security_scheme = HTTPBearer(auto_error=False)


async def record_audit_event(
    db: AsyncSession,
    action: str,
    status_code: int,
    user_id: Optional[uuid.UUID] = None,
    ip_address: Optional[str] = None,
) -> None:
    """Record an action in audit_logs without logging raw journal text or sensitive credentials."""
    try:
        audit_entry = AuditLog(
            user_id=user_id,
            action=action,
            ip_address=ip_address,
            status_code=status_code,
        )
        db.add(audit_entry)
        await db.flush()
    except Exception as exc:
        logger.error("Failed to record audit event: %s", exc)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_async_db),
) -> User:
    """Strict JWT authentication dependency.
    Validates token signature, expiration, token type, and blacklist (revoked jti).
    Enforces that user exists and is active.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    try:
        payload = decode_token(token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type: access token required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    jti = payload.get("jti")
    if not jti:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token: missing jti claim.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if jti has been revoked
    revocation_stmt = select(RevokedToken).where(RevokedToken.jti == jti)
    revocation_result = await db.execute(revocation_stmt)
    if revocation_result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token: missing subject claim.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_uuid = uuid.UUID(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed subject identifier in token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_stmt = select(User).where(User.id == user_uuid)
    user_result = await db.execute(user_stmt)
    user = user_result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated.",
        )

    return user
