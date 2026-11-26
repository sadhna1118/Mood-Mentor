"""Emotion analysis endpoints with pipeline visualizer timing and safety escalation."""
import time
import io
import csv
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_async_db, get_current_user, limiter, record_audit_event
from app.config import settings
from app.models.entities import User, JournalNote, EmotionLog, Recommendation
from app.schemas.analysis import (
    AnalyzeRequest,
    AnalyzeResponse,
    PipelineLatency,
    BatchAnalyzeResponse,
    BatchAnalyzeItemResult,
)
from app.security.crypto import encrypt_text
from app.security.sanitization import sanitize_text_input
from app.ml.preprocessor import preprocess_text
from app.ml.vader_baseline import compute_vader_sentiment
from app.ml.safety_guardrail import evaluate_safety_guardrail
from app.ml.emotion_engine import emotion_engine
from app.ml.recommender import generate_recommendations

router = APIRouter(prefix="", tags=["Emotion Analysis & Pipeline"])


async def get_user_category_affinities(user_id, db: AsyncSession) -> Dict[str, Dict[str, int]]:
    """Retrieve historical accepted/rejected counts per category for the current user."""
    stmt = select(Recommendation.category, Recommendation.status).where(
        Recommendation.user_id == user_id,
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
    return affinities


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    summary="Analyze text through Preprocess -> VADER -> Emotion Engine -> Guardrail -> Recommender",
)
@limiter.limit(settings.RATE_LIMIT_ANALYZE)
async def analyze_reflection(
    payload: AnalyzeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    total_start_time = time.perf_counter()

    # Sanitization
    sanitized_input = sanitize_text_input(payload.text)
    if not sanitized_input:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Text entry cannot be empty after sanitization.",
        )

    # -------------------------------------------------------------
    # STAGE 1: Safety Escalation Guardrail (Runs FIRST)
    # -------------------------------------------------------------
    is_crisis, escalation_card = evaluate_safety_guardrail(sanitized_input)
    if is_crisis:
        total_ms = round((time.perf_counter() - total_start_time) * 1000, 2)
        latency_info = PipelineLatency(
            preprocess_ms=0.5,
            vader_ms=0.0,
            transformer_ms=0.0,
            total_ms=total_ms,
        )

        # Log safety event in audit logs (without raw text)
        await record_audit_event(
            db=db,
            action="SAFETY_ESCALATION_TRIGGERED",
            status_code=200,
            user_id=current_user.id,
            ip_address=request.client.host if request.client else None,
        )

        # Store note & safety flag if user consent given
        log_id = None
        if payload.store_history and current_user.consent_given:
            encrypted_content = encrypt_text(sanitized_input)
            note = JournalNote(
                user_id=current_user.id,
                encrypted_text=encrypted_content,
                source_type="api",
                char_count=len(sanitized_input),
            )
            db.add(note)
            await db.flush()

            emo_log = EmotionLog(
                user_id=current_user.id,
                note_id=note.id,
                vader_scores={"neg": 0.9, "neu": 0.1, "pos": 0.0, "compound": -0.9},
                emotion_probabilities={"fear": 0.5, "sadness": 0.5},
                primary_emotions=["crisis_escalation"],
                uncertainty_score=0.0,
                is_uncertain=False,
                safety_flag=True,
                pipeline_latency_ms=latency_info.model_dump(),
            )
            db.add(emo_log)
            await db.flush()
            log_id = emo_log.id

        return AnalyzeResponse(
            status="safety_escalation",
            safety_flag=True,
            escalation_card=escalation_card,
            vader_scores={"neg": 0.9, "neu": 0.1, "pos": 0.0, "compound": -0.9},
            emotion_probabilities={"fear": 0.5, "sadness": 0.5},
            primary_emotions=["crisis_escalation"],
            uncertainty_score=0.0,
            is_uncertain=False,
            clarity_label="Urgent Safety Escalation",
            pipeline_latency_ms=latency_info,
            engine_mode=emotion_engine.engine_mode,
            recommendations=None,
            log_id=log_id,
        )

    # -------------------------------------------------------------
    # STAGE 2: Preprocessor + VADER Baseline
    # -------------------------------------------------------------
    preprocess_start = time.perf_counter()
    cleaned_text, original_len = preprocess_text(sanitized_input)
    preprocess_ms = round((time.perf_counter() - preprocess_start) * 1000, 2)

    vader_start = time.perf_counter()
    vader_scores = compute_vader_sentiment(cleaned_text)
    vader_ms = round((time.perf_counter() - vader_start) * 1000, 2)

    # -------------------------------------------------------------
    # STAGE 3: DistilBERT Multi-Label Emotion Engine + Uncertainty
    # -------------------------------------------------------------
    transformer_start = time.perf_counter()
    prediction = emotion_engine.predict(cleaned_text)
    transformer_ms = round((time.perf_counter() - transformer_start) * 1000, 2)

    total_ms = round((time.perf_counter() - total_start_time) * 1000, 2)
    latency_info = PipelineLatency(
        preprocess_ms=preprocess_ms,
        vader_ms=vader_ms,
        transformer_ms=transformer_ms,
        total_ms=total_ms,
    )

    # -------------------------------------------------------------
    # STAGE 4: Contextual Wellness Recommender
    # -------------------------------------------------------------
    user_affinities = await get_user_category_affinities(current_user.id, db)
    raw_recommendations = generate_recommendations(
        emotion_probabilities=prediction["probabilities"],
        primary_emotions=prediction["primary_emotions"],
        user_category_affinities=user_affinities,
        limit=3,
    )

    # -------------------------------------------------------------
    # PERSISTENCE (If consent granted and store_history=True)
    # -------------------------------------------------------------
    log_id = None
    created_recommendations = []

    if payload.store_history and current_user.consent_given:
        encrypted_content = encrypt_text(sanitized_input)
        note = JournalNote(
            user_id=current_user.id,
            encrypted_text=encrypted_content,
            source_type="api",
            char_count=original_len,
        )
        db.add(note)
        await db.flush()

        emo_log = EmotionLog(
            user_id=current_user.id,
            note_id=note.id,
            vader_scores=vader_scores,
            emotion_probabilities=prediction["probabilities"],
            primary_emotions=prediction["primary_emotions"],
            uncertainty_score=prediction["uncertainty_score"],
            is_uncertain=prediction["is_uncertain"],
            safety_flag=False,
            pipeline_latency_ms=latency_info.model_dump(),
        )
        db.add(emo_log)
        await db.flush()
        log_id = emo_log.id

        for rec in raw_recommendations:
            rec_entity = Recommendation(
                user_id=current_user.id,
                emotion_log_id=emo_log.id,
                title=rec["title"],
                category=rec["category"],
                description=rec["description"],
                rationale=rec["rationale"],
                status="pending",
            )
            db.add(rec_entity)
            await db.flush()
            created_recommendations.append({
                "id": str(rec_entity.id),
                "title": rec_entity.title,
                "category": rec_entity.category,
                "description": rec_entity.description,
                "rationale": rec_entity.rationale,
                "status": rec_entity.status,
            })
    else:
        created_recommendations = [
            {
                "id": None,
                "title": rec["title"],
                "category": rec["category"],
                "description": rec["description"],
                "rationale": rec["rationale"],
                "status": "pending",
            }
            for rec in raw_recommendations
        ]

    return AnalyzeResponse(
        status="success",
        safety_flag=False,
        escalation_card=None,
        vader_scores=vader_scores,
        emotion_probabilities=prediction["probabilities"],
        primary_emotions=prediction["primary_emotions"],
        uncertainty_score=prediction["uncertainty_score"],
        is_uncertain=prediction["is_uncertain"],
        clarity_label=prediction["clarity_label"],
        pipeline_latency_ms=latency_info,
        engine_mode=prediction["engine_mode"],
        recommendations=created_recommendations,
        log_id=log_id,
    )


@router.post(
    "/analyze/batch",
    response_model=BatchAnalyzeResponse,
    summary="Batch analyze entries from an uploaded .txt or .csv file",
)
async def analyze_batch_file(
    file: UploadFile = File(...),
    request: Request = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    # Validate extension
    filename = file.filename or ""
    if not (filename.endswith(".txt") or filename.endswith(".csv")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only .txt and .csv files are supported.",
        )

    # Read content with strict size check (< 2MB)
    content_bytes = await file.read()
    if len(content_bytes) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size limit of {settings.MAX_UPLOAD_SIZE_BYTES} bytes.",
        )

    try:
        text_content = content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text_content = content_bytes.decode("latin-1")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to decode file content as text.",
            )

    entries: List[str] = []
    if filename.endswith(".csv"):
        try:
            csv_reader = csv.reader(io.StringIO(text_content))
            header = next(csv_reader, None)
            text_col_idx = 0
            if header:
                for idx, col in enumerate(header):
                    if col.strip().lower() in ("text", "entry", "reflection", "journal"):
                        text_col_idx = idx
                        break
            for row in csv_reader:
                if row and len(row) > text_col_idx:
                    val = row[text_col_idx].strip()
                    if val:
                        entries.append(val)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to parse CSV file: {exc}",
            )
    else:  # .txt file
        for line in text_content.splitlines():
            clean_line = line.strip()
            if clean_line:
                entries.append(clean_line)

    if not entries:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="File contains no non-empty text entries.",
        )

    if len(entries) > 100:
        entries = entries[:100]  # Cap at 100 items per batch to preserve API SLA

    results: List[BatchAnalyzeItemResult] = []
    safety_flag_count = 0
    latencies: List[float] = []

    for idx, entry_text in enumerate(entries):
        start_t = time.perf_counter()
        sanitized = sanitize_text_input(entry_text)
        is_crisis, _ = evaluate_safety_guardrail(sanitized)

        if is_crisis:
            safety_flag_count += 1
            lat = round((time.perf_counter() - start_t) * 1000, 2)
            latencies.append(lat)
            results.append(
                BatchAnalyzeItemResult(
                    index=idx + 1,
                    text_snippet=sanitized[:60] + "...",
                    safety_flag=True,
                    primary_emotions=["crisis_escalation"],
                    vader_compound=-0.9,
                    clarity_label="Urgent Safety Escalation",
                    latency_ms=lat,
                )
            )
            continue

        cleaned, _ = preprocess_text(sanitized)
        vader_res = compute_vader_sentiment(cleaned)
        pred = emotion_engine.predict(cleaned)
        lat = round((time.perf_counter() - start_t) * 1000, 2)
        latencies.append(lat)

        results.append(
            BatchAnalyzeItemResult(
                index=idx + 1,
                text_snippet=cleaned[:60] + ("..." if len(cleaned) > 60 else ""),
                safety_flag=False,
                primary_emotions=pred["primary_emotions"],
                vader_compound=vader_res["compound"],
                clarity_label=pred["clarity_label"],
                latency_ms=lat,
            )
        )

    avg_latency = round(sum(latencies) / len(latencies), 2) if latencies else 0.0

    return BatchAnalyzeResponse(
        total_processed=len(entries),
        safety_flag_count=safety_flag_count,
        average_latency_ms=avg_latency,
        results=results,
    )
