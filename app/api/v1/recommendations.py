"""Recommendations and user feedback actions."""
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_async_db, get_current_user
from app.models.entities import User, Recommendation
from app.schemas.recommendation import (
    RecommendRequest,
    RecommendationResponse,
    FeedbackRequest,
    FeedbackResponse,
)
from app.ml.recommender import generate_recommendations

router = APIRouter(prefix="", tags=["Wellness Recommendations"])


@router.post(
    "/recommend",
    response_model=List[Dict[str, Any]],
    summary="Generate contextual recommendations for given emotion distribution",
)
async def get_standalone_recommendations(
    payload: RecommendRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Generate 3 contextual wellness recommendations adapted to the user's historical preferences."""
    # Query current user's category feedback
    stmt = select(Recommendation.category, Recommendation.status).where(
        Recommendation.user_id == current_user.id,
        Recommendation.status.in_(["accepted", "rejected"]),
    )
    result = await db.execute(stmt)
    affinities: Dict[str, Dict[str, int]] = {}
    for row in result.all():
        cat, stat = row[0], row[1]
        if cat not in affinities:
            affinities[cat] = {"accepted": 0, "rejected": 0}
        if stat == "accepted":
            affinities[cat]["accepted"] += 1
        elif stat == "rejected":
            affinities[cat]["rejected"] += 1

    recommendations = generate_recommendations(
        emotion_probabilities=payload.emotion_probabilities,
        primary_emotions=payload.primary_emotions,
        user_category_affinities=affinities,
        limit=3,
    )
    return recommendations


@router.post(
    "/recommendations/{rec_id}/feedback",
    response_model=FeedbackResponse,
    summary="Record user accept/reject feedback to adapt future suggestions",
)
async def submit_recommendation_feedback(
    rec_id: uuid.UUID,
    payload: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Strict IDOR defense: verified user must match recommendation's user_id."""
    stmt = select(Recommendation).where(
        Recommendation.id == rec_id,
        Recommendation.user_id == current_user.id,
    )
    result = await db.execute(stmt)
    recommendation = result.scalar_one_or_none()

    if recommendation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation not found or access denied.",
        )

    recommendation.status = payload.status
    recommendation.feedback_note = payload.feedback_note
    recommendation.responded_at = datetime.now(timezone.utc)

    db.add(recommendation)
    await db.flush()

    return FeedbackResponse(
        id=recommendation.id,
        status=recommendation.status,
        feedback_note=recommendation.feedback_note,
        responded_at=recommendation.responded_at,
        message=f"Feedback '{payload.status}' successfully recorded.",
    )
