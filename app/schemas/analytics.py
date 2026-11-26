"""Analytics and performance metrics schemas."""
from typing import List, Dict, Optional
from pydantic import BaseModel


class EmotionDistributionItem(BaseModel):
    emotion: str
    count: int
    percentage: float


class TimelinePoint(BaseModel):
    date: str
    primary_emotion: str
    vader_compound: float
    is_uncertain: bool


class CategoryAcceptanceItem(BaseModel):
    category: str
    accepted: int
    rejected: int
    total: int
    rate_percent: float


class AnalyticsSummaryResponse(BaseModel):
    total_reflections: int
    total_recommendations: int
    accepted_recommendations: int
    rejected_recommendations: int
    acceptance_rate_percent: float
    most_frequent_emotion: str
    vader_avg_compound: float
    average_pipeline_latency_ms: float
    emotion_distribution: List[EmotionDistributionItem]
    timeline: List[TimelinePoint]
    category_breakdown: List[CategoryAcceptanceItem]


class PerformanceMetricsResponse(BaseModel):
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    max_latency_ms: float
    total_requests_recorded: int
    target_met_p95_under_500ms: bool
    acceptance_rate_percent: float
    target_met_acceptance_above_75: bool
    status: str = "healthy"
