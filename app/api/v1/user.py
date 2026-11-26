"""User privacy, consent management, and Right-to-be-Forgotten controls."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.api.dependencies import get_async_db, get_current_user, record_audit_event
from app.models.entities import User, JournalNote, EmotionLog, Recommendation, GeneratedReport
from app.schemas.auth import UserResponse, ConsentUpdateRequest

router = APIRouter(prefix="/user", tags=["User Privacy & Consent"])


@router.get(
    "/consent",
    response_model=UserResponse,
    summary="View current user consent and account status",
)
async def get_consent_status(current_user: User = Depends(get_current_user)):
    return current_user


@router.put(
    "/consent",
    response_model=UserResponse,
    summary="Update explicit consent (opt-in or opt-out of reflection storage)",
)
async def update_consent(
    payload: ConsentUpdateRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    current_user.consent_given = payload.consent_given
    if payload.consent_version:
        current_user.consent_version = payload.consent_version
    current_user.consent_timestamp = datetime.now(timezone.utc)

    db.add(current_user)
    await db.flush()

    await record_audit_event(
        db=db,
        action=f"CONSENT_UPDATE_{'OPT_IN' if payload.consent_given else 'OPT_OUT'}",
        status_code=200,
        user_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return current_user


@router.delete(
    "/data",
    status_code=status.HTTP_200_OK,
    summary="Right to be Forgotten: Hard-delete all user journal notes, emotion logs, and recommendations",
)
async def delete_user_data(
    delete_account: bool = False,
    request: Request = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Enforce complete cascading hard-delete of user's personal sensitive records.
    Strict IDOR prevention: filters solely by current_user.id.
    """
    user_id = current_user.id

    if delete_account:
        # Delete user record (cascading deletes handle related tables)
        await db.delete(current_user)
        await db.flush()
        action_name = "DATA_PURGE_ACCOUNT_DELETED"
    else:
        # Purge only sensitive records while retaining user account
        await db.execute(delete(JournalNote).where(JournalNote.user_id == user_id))
        await db.execute(delete(EmotionLog).where(EmotionLog.user_id == user_id))
        await db.execute(delete(Recommendation).where(Recommendation.user_id == user_id))
        await db.execute(delete(GeneratedReport).where(GeneratedReport.user_id == user_id))
        await db.flush()
        action_name = "DATA_PURGE_RECORDS_DELETED"

    await record_audit_event(
        db=db,
        action=action_name,
        status_code=200,
        user_id=None if delete_account else user_id,
        ip_address=request.client.host if request and request.client else None,
    )

    return {
        "status": "success",
        "message": "All personal journal text, emotion logs, and recommendations have been permanently deleted.",
        "account_deleted": delete_account,
    }
