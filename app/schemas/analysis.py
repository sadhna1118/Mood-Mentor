"""Emotion analysis schemas with multi-stage timing and uncertainty indicators."""
import uuid
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Raw reflection or journal entry.")
    store_history: bool = Field(default=True, description="Opt-in to store encrypted reflection in personal history.")


class PipelineLatency(BaseModel):
    preprocess_ms: float
    vader_ms: float
    transformer_ms: float
    total_ms: float


class AnalyzeResponse(BaseModel):
    status: str = "success"
    safety_flag: bool = False
    escalation_card: Optional[Dict[str, Any]] = None
    vader_scores: Optional[Dict[str, float]] = None
    emotion_probabilities: Optional[Dict[str, float]] = None
    primary_emotions: Optional[List[str]] = None
    uncertainty_score: Optional[float] = None
    is_uncertain: Optional[bool] = None
    clarity_label: Optional[str] = None
    pipeline_latency_ms: PipelineLatency
    engine_mode: str
    recommendations: Optional[List[Dict[str, Any]]] = None
    log_id: Optional[uuid.UUID] = None
    non_diagnostic_notice: str = (
        "MoodMentor provides probabilistic emotional-tone signals for wellness reflection only, "
        "not medical or psychological diagnoses."
    )


class BatchAnalyzeItemResult(BaseModel):
    index: int
    text_snippet: str
    safety_flag: bool
    primary_emotions: Optional[List[str]] = None
    vader_compound: Optional[float] = None
    clarity_label: Optional[str] = None
    latency_ms: float


class BatchAnalyzeResponse(BaseModel):
    total_processed: int
    safety_flag_count: int
    average_latency_ms: float
    results: List[BatchAnalyzeItemResult]
