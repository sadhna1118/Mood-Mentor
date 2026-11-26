"""Authentication routes: Register, Login, Refresh, Logout."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_async_db, limiter, record_audit_event, get_current_user
from app.config import settings
from app.models.entities import User, RevokedToken
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    UserResponse,
)
from app.security.passwords import hash_password, verify_password
from app.security.tokens import create_token, decode_token

router = APIRouter(prefix="/auth", tags=["Authentication & Privacy"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user with explicit privacy consent",
)
async def register_user(
    payload: RegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
):
    # Check if email is already registered
    existing_stmt = select(User).where(User.email == payload.email.lower())
    existing_result = await db.execute(existing_stmt)
    if existing_result.scalar_one_or_none() is not None:
        await record_audit_event(
            db=db,
            action="AUTH_REGISTER_FAIL_EMAIL_EXISTS",
            status_code=400,
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists.",
        )

    hashed_pw = hash_password(payload.password)
    new_user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        password_hash=hashed_pw,
        consent_given=payload.consent_given,
        consent_version=payload.consent_version,
        consent_timestamp=datetime.now(timezone.utc),
        is_active=True,
    )
    db.add(new_user)
    await db.flush()

    await record_audit_event(
        db=db,
        action="AUTH_REGISTER_SUCCESS",
        status_code=201,
        user_id=new_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return new_user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate user and receive JWT access & refresh tokens",
)
@limiter.limit(settings.RATE_LIMIT_LOGIN)
async def login_user(
    payload: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
):
    user_stmt = select(User).where(User.email == payload.email.lower())
    user_result = await db.execute(user_stmt)
    user = user_result.scalar_one_or_none()

    if user is None or not verify_password(payload.password, user.password_hash):
        await record_audit_event(
            db=db,
            action="AUTH_LOGIN_FAIL",
            status_code=401,
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )

    access_token, _, _ = create_token(subject=str(user.id), token_type="access")
    refresh_token, _, _ = create_token(subject=str(user.id), token_type="refresh")

    await record_audit_event(
        db=db,
        action="AUTH_LOGIN_SUCCESS",
        status_code=200,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Rotate refresh token and obtain fresh access token",
)
async def refresh_token(
    payload: RefreshTokenRequest,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
):
    try:
        decoded = decode_token(payload.refresh_token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    if decoded.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Provided token is not a refresh token.",
        )

    old_jti = decoded.get("jti")
    # Verify old jti was not revoked
    revoked_stmt = select(RevokedToken).where(RevokedToken.jti == old_jti)
    revoked_res = await db.execute(revoked_stmt)
    if revoked_res.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked.",
        )

    # Blacklist old refresh token
    exp_timestamp = decoded.get("exp", int(datetime.now(timezone.utc).timestamp()))
    revocation = RevokedToken(
        jti=old_jti,
        expires_at=datetime.fromtimestamp(exp_timestamp, tz=timezone.utc),
    )
    db.add(revocation)

    user_id = decoded.get("sub")
    new_access_token, _, _ = create_token(subject=user_id, token_type="access")
    new_refresh_token, _, _ = create_token(subject=user_id, token_type="refresh")

    await db.flush()

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Revoke current access token and securely log out",
)
async def logout_user(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    # Extract token from header
    auth_header = request.headers.get("authorization", "")
    token_str = auth_header.replace("Bearer ", "").strip()
    try:
        payload = decode_token(token_str)
        jti = payload.get("jti")
        exp_timestamp = payload.get("exp", int(datetime.now(timezone.utc).timestamp()))
        if jti:
            revocation = RevokedToken(
                jti=jti,
                expires_at=datetime.fromtimestamp(exp_timestamp, tz=timezone.utc),
            )
            db.add(revocation)
            await db.flush()
    except Exception as exc:
        logger.debug("Non-critical token parsing note during logout: %s", exc)

    await record_audit_event(
        db=db,
        action="AUTH_LOGOUT",
        status_code=200,
        user_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Logged out successfully. Token has been revoked."}
