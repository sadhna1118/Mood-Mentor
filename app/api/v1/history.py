"""Private user history retrieval and single entry deletion."""
import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.api.dependencies import get_async_db, get_current_user
from app.models.entities import User, EmotionLog, JournalNote, Recommendation
from app.schemas.history import HistoryResponse, HistoryItem
from app.schemas.recommendation import RecommendationResponse
from app.security.crypto import decrypt_text

router = APIRouter(prefix="/history", tags=["History & Logs"])


@router.get(
    "",
    response_model=HistoryResponse,
    summary="Retrieve paginated history of the authenticated user's reflections",
)
async def get_user_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    emotion: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Strict IDOR: Filter strictly by current_user.id."""
    base_query = select(EmotionLog).where(EmotionLog.user_id == current_user.id)

    if start_date:
        base_query = base_query.where(EmotionLog.created_at >= start_date)
    if end_date:
        base_query = base_query.where(EmotionLog.created_at <= end_date)

    # Count total
    count_stmt = select(func.count()).select_from(base_query.subquery())
    total_count = (await db.execute(count_stmt)).scalar() or 0

    # Pagination & sorting
    offset = (page - 1) * page_size
    query = base_query.order_by(desc(EmotionLog.created_at)).offset(offset).limit(page_size)
    result = await db.execute(query)
    logs = result.scalars().all()

    items = []
    for log in logs:
        # Fetch associated note if present
        plain_text = None
        source_type = "api"
        char_count = 0
        if log.note_id:
            note_stmt = select(JournalNote).where(
                JournalNote.id == log.note_id,
                JournalNote.user_id == current_user.id,
            )
            note_res = await db.execute(note_stmt)
            note = note_res.scalar_one_or_none()
            if note:
                source_type = note.source_type
                char_count = note.char_count
                try:
                    plain_text = decrypt_text(note.encrypted_text)
                except Exception:
                    plain_text = "[Decryption Unavailable]"

        # Fetch associated recommendations
        rec_stmt = select(Recommendation).where(
            Recommendation.emotion_log_id == log.id,
            Recommendation.user_id == current_user.id,
        )
        rec_res = await db.execute(rec_stmt)
        recs = rec_res.scalars().all()

        rec_models = [
            RecommendationResponse(
                id=r.id,
                emotion_log_id=r.emotion_log_id,
                title=r.title,
                category=r.category,
                description=r.description,
                rationale=r.rationale,
                status=r.status,
                feedback_note=r.feedback_note,
                responded_at=r.responded_at,
                created_at=r.created_at,
            )
            for r in recs
        ]

        # Filter by emotion if specified
        if emotion and emotion.lower() not in [e.lower() for e in log.primary_emotions]:
            continue

        items.append(
            HistoryItem(
                id=log.id,
                created_at=log.created_at,
                original_text=plain_text,
                source_type=source_type,
                char_count=char_count,
                vader_scores=log.vader_scores,
                emotion_probabilities=log.emotion_probabilities,
                primary_emotions=log.primary_emotions,
                uncertainty_score=log.uncertainty_score,
                is_uncertain=log.is_uncertain,
                safety_flag=log.safety_flag,
                pipeline_latency_ms=log.pipeline_latency_ms,
                recommendations=rec_models,
            )
        )

    return HistoryResponse(
        total_count=total_count,
        page=page,
        page_size=page_size,
        items=items,
    )


@router.delete(
    "/{log_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a single journal/emotion entry",
)
async def delete_history_entry(
    log_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Strict IDOR: Ensure log belongs strictly to current_user."""
    stmt = select(EmotionLog).where(
        EmotionLog.id == log_id,
        EmotionLog.user_id == current_user.id,
    )
    result = await db.execute(stmt)
    log = result.scalar_one_or_none()

    if log is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History entry not found or access denied.",
        )

    # Delete journal note if attached
    if log.note_id:
        note_stmt = select(JournalNote).where(
            JournalNote.id == log.note_id,
            JournalNote.user_id == current_user.id,
        )
        note_res = await db.execute(note_stmt)
        note = note_res.scalar_one_or_none()
        if note:
            await db.delete(note)

    await db.delete(log)
    await db.flush()

    return {"status": "success", "message": "History entry deleted successfully."}
