"""Personal trends summary, emotional distribution, and performance metrics."""
from collections import Counter
from datetime import datetime, timezone
from typing import List, Dict
import numpy as np
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.api.dependencies import get_async_db, get_current_user
from app.models.entities import User, EmotionLog, Recommendation
from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    EmotionDistributionItem,
    TimelinePoint,
    CategoryAcceptanceItem,
    PerformanceMetricsResponse,
)

router = APIRouter(prefix="", tags=["Analytics & KPIs"])


@router.get(
    "/analytics/summary",
    response_model=AnalyticsSummaryResponse,
    summary="Get user-specific emotion trends, acceptance KPIs, and pipeline latencies",
)
async def get_analytics_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Strict IDOR: queries strictly current_user.id."""
    # 1. Fetch emotion logs
    logs_stmt = select(EmotionLog).where(
        EmotionLog.user_id == current_user.id
    ).order_by(EmotionLog.created_at)
    logs_result = await db.execute(logs_stmt)
    logs = logs_result.scalars().all()

    total_reflections = len(logs)

    # Compute emotion counts & timeline
    emotion_counter = Counter()
    vader_compounds = []
    latencies = []
    timeline: List[TimelinePoint] = []

    for log in logs:
        # Primary emotions tally
        for emo in log.primary_emotions:
            if emo != "crisis_escalation":
                emotion_counter[emo] += 1

        compound = log.vader_scores.get("compound", 0.0)
        vader_compounds.append(compound)

        if "total_ms" in log.pipeline_latency_ms:
            latencies.append(log.pipeline_latency_ms["total_ms"])

        top_emo = log.primary_emotions[0] if log.primary_emotions else "neutral"
        date_str = log.created_at.strftime("%Y-%m-%d %H:%M")
        timeline.append(
            TimelinePoint(
                date=date_str,
                primary_emotion=top_emo,
                vader_compound=compound,
                is_uncertain=log.is_uncertain,
            )
        )

    # Emotion distribution percentages
    total_emotions_counted = sum(emotion_counter.values())
    emotion_distribution: List[EmotionDistributionItem] = []
    for emo, count in emotion_counter.most_common():
        pct = round((count / total_emotions_counted) * 100, 1) if total_emotions_counted > 0 else 0.0
        emotion_distribution.append(EmotionDistributionItem(emotion=emo, count=count, percentage=pct))

    most_frequent = emotion_counter.most_common(1)[0][0] if emotion_counter else "None yet"
    avg_compound = round(float(np.mean(vader_compounds)), 4) if vader_compounds else 0.0
    avg_latency = round(float(np.mean(latencies)), 2) if latencies else 0.0

    # 2. Fetch recommendations stats
    recs_stmt = select(Recommendation).where(Recommendation.user_id == current_user.id)
    recs_result = await db.execute(recs_stmt)
    recs = recs_result.scalars().all()

    total_recs = len(recs)
    accepted = sum(1 for r in recs if r.status == "accepted")
    rejected = sum(1 for r in recs if r.status == "rejected")
    decided = accepted + rejected
    acceptance_rate = round((accepted / decided) * 100, 1) if decided > 0 else 0.0

    # Category breakdown
    cat_counts: Dict[str, Dict[str, int]] = {}
    for r in recs:
        cat = r.category
        if cat not in cat_counts:
            cat_counts[cat] = {"accepted": 0, "rejected": 0, "total": 0}
        cat_counts[cat]["total"] += 1
        if r.status == "accepted":
            cat_counts[cat]["accepted"] += 1
        elif r.status == "rejected":
            cat_counts[cat]["rejected"] += 1

    category_breakdown: List[CategoryAcceptanceItem] = []
    for cat, data in cat_counts.items():
        sub_decided = data["accepted"] + data["rejected"]
        rate = round((data["accepted"] / sub_decided) * 100, 1) if sub_decided > 0 else 0.0
        category_breakdown.append(
            CategoryAcceptanceItem(
                category=cat,
                accepted=data["accepted"],
                rejected=data["rejected"],
                total=data["total"],
                rate_percent=rate,
            )
        )

    return AnalyticsSummaryResponse(
        total_reflections=total_reflections,
        total_recommendations=total_recs,
        accepted_recommendations=accepted,
        rejected_recommendations=rejected,
        acceptance_rate_percent=acceptance_rate,
        most_frequent_emotion=most_frequent,
        vader_avg_compound=avg_compound,
        average_pipeline_latency_ms=avg_latency,
        emotion_distribution=emotion_distribution,
        timeline=timeline,
        category_breakdown=category_breakdown,
    )


@router.get(
    "/metrics/performance",
    response_model=PerformanceMetricsResponse,
    summary="Real-time rolling p50/p95/p99 latency stats and acceptance KPIs",
)
async def get_performance_metrics(db: AsyncSession = Depends(get_async_db)):
    """Compute SLA latency percentiles across system emotion logs."""
    stmt = select(EmotionLog.pipeline_latency_ms).order_by(desc(EmotionLog.created_at)).limit(500)
    res = await db.execute(stmt)
    rows = res.scalars().all()

    latencies = []
    for row in rows:
        if isinstance(row, dict) and "total_ms" in row:
            latencies.append(row["total_ms"])

    if latencies:
        p50 = round(float(np.percentile(latencies, 50)), 2)
        p95 = round(float(np.percentile(latencies, 95)), 2)
        p99 = round(float(np.percentile(latencies, 99)), 2)
        max_lat = round(float(np.max(latencies)), 2)
    else:
        p50, p95, p99, max_lat = 0.0, 0.0, 0.0, 0.0

    # Global suggestion acceptance rate
    rec_stmt = select(Recommendation.status).where(Recommendation.status.in_(["accepted", "rejected"]))
    rec_res = await db.execute(rec_stmt)
    all_statuses = rec_res.scalars().all()

    accepted = sum(1 for s in all_statuses if s == "accepted")
    total_decided = len(all_statuses)
    acceptance_rate = round((accepted / total_decided) * 100, 1) if total_decided > 0 else 0.0

    return PerformanceMetricsResponse(
        p50_latency_ms=p50,
        p95_latency_ms=p95,
        p99_latency_ms=p99,
        max_latency_ms=max_lat,
        total_requests_recorded=len(latencies),
        target_met_p95_under_500ms=(p95 < 500.0) if latencies else True,
        acceptance_rate_percent=acceptance_rate,
        target_met_acceptance_above_75=(acceptance_rate >= 75.0) if total_decided > 0 else True,
        status="healthy",
    )
