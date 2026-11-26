"""Recommendation and feedback schemas."""
import uuid
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field


class RecommendRequest(BaseModel):
    emotion_probabilities: dict[str, float] = Field(..., description="Multi-label emotion probability distribution.")
    primary_emotions: list[str] = Field(default_factory=list, description="Top detected emotion labels.")


class RecommendationResponse(BaseModel):
    id: uuid.UUID
    emotion_log_id: Optional[uuid.UUID] = None
    title: str
    category: str
    description: str
    rationale: str
    status: str
    feedback_note: Optional[str] = None
    responded_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class FeedbackRequest(BaseModel):
    status: Literal["accepted", "rejected"] = Field(..., description="User feedback status.")
    feedback_note: Optional[str] = Field(None, max_length=500, description="Optional brief reason for feedback.")


class FeedbackResponse(BaseModel):
    id: uuid.UUID
    status: str
    feedback_note: Optional[str] = None
    responded_at: datetime
    message: str = "Thank you! Your feedback helps calibrate future suggestions."
