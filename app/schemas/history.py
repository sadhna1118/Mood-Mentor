"""Private user history schemas with pagination and filtering."""
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from app.schemas.recommendation import RecommendationResponse


class HistoryItem(BaseModel):
    id: uuid.UUID
    created_at: datetime
    original_text: Optional[str] = None
    source_type: str = "api"
    char_count: int = 0
    vader_scores: Dict[str, float]
    emotion_probabilities: Dict[str, float]
    primary_emotions: List[str]
    uncertainty_score: float
    is_uncertain: bool
    safety_flag: bool
    pipeline_latency_ms: Dict[str, float]
    recommendations: List[RecommendationResponse] = []


class HistoryResponse(BaseModel):
    total_count: int
    page: int
    page_size: int
    items: List[HistoryItem]
