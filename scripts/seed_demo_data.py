"""Seed demo user account and 14 days of realistic reflection & feedback history."""
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, delete

# Ensure root directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import SessionLocal, sync_engine, Base
from app.models.entities import User, JournalNote, EmotionLog, Recommendation
from app.security.passwords import hash_password
from app.security.crypto import encrypt_text

import secrets
DEMO_EMAIL = os.environ.get("DEMO_USER_EMAIL", "demo@moodmentor.ai")
DEMO_PASSWORD = os.environ.get("DEMO_USER_PASSWORD") or f"{secrets.token_urlsafe(12)}A1@"
DEMO_NAME = "Dr. Maya Lin (Demo Mentor)"

# 14 realistic journal entries spanning emotional tones and acceptance statuses
DEMO_ENTRIES = [
    {
        "days_ago": 13,
        "text": "Started my new role as team lead today. Felt excited but also anxious about all the upcoming deliverables.",
        "primary": ["joy", "fear"],
        "compound": 0.42,
        "probs": {"joy": 0.52, "fear": 0.35, "sadness": 0.05, "anger": 0.03, "love": 0.03, "surprise": 0.02},
        "uncertain": True,
        "recs": [
            {"title": "Diaphragmatic Breath Reset", "cat": "Mindfulness & Grounding", "stat": "accepted"},
            {"title": "Micro-Gratitude Inventory", "cat": "Cognitive Reflection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 12,
        "text": "Extremely frustrating meeting. Our team's proposed architecture was dismissed without a valid rationale.",
        "primary": ["anger"],
        "compound": -0.68,
        "probs": {"anger": 0.78, "sadness": 0.12, "fear": 0.05, "joy": 0.02, "love": 0.01, "surprise": 0.02},
        "uncertain": False,
        "recs": [
            {"title": "Shoulder & Neck Tension Release", "cat": "Physical Movement", "stat": "accepted"},
            {"title": "Box Breathing Pause (4-4-4-4)", "cat": "Mindfulness & Grounding", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 11,
        "text": "Spent a relaxing evening cooking dinner with my partner. Feeling so peaceful and warm.",
        "primary": ["love", "joy"],
        "compound": 0.85,
        "probs": {"love": 0.65, "joy": 0.28, "surprise": 0.03, "fear": 0.02, "sadness": 0.01, "anger": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Shared Joy Reflection", "cat": "Social Connection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 10,
        "text": "I feel lonely and disconnected today. Working remotely has been harder than expected this week.",
        "primary": ["sadness"],
        "compound": -0.55,
        "probs": {"sadness": 0.82, "fear": 0.08, "anger": 0.04, "joy": 0.03, "love": 0.02, "surprise": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Low-Stakes Connection Ping", "cat": "Social Connection", "stat": "accepted"},
            {"title": "10-Minute Mindful Stroll", "cat": "Physical Movement", "stat": "rejected"},
        ],
    },
    {
        "days_ago": 9,
        "text": "Terrified of the executive board demo tomorrow. What if our live deployment fails on stage?",
        "primary": ["fear"],
        "compound": -0.49,
        "probs": {"fear": 0.84, "sadness": 0.06, "anger": 0.04, "surprise": 0.03, "joy": 0.02, "love": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "5-4-3-2-1 Sensory Grounding", "cat": "Mindfulness & Grounding", "stat": "accepted"},
            {"title": "Compassionate Thought Inquiry", "cat": "Cognitive Reflection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 8,
        "text": "The executive demo was a roaring success! Everyone loved our latency benchmark and clean UI.",
        "primary": ["joy", "surprise"],
        "compound": 0.91,
        "probs": {"joy": 0.74, "surprise": 0.18, "love": 0.04, "fear": 0.02, "sadness": 0.01, "anger": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Anchoring Personal Joy", "cat": "Cognitive Reflection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 7,
        "text": "Took a quiet Sunday walk through the park. Sunlight filtering through the pine needles was gorgeous.",
        "primary": ["joy", "love"],
        "compound": 0.76,
        "probs": {"joy": 0.55, "love": 0.35, "surprise": 0.05, "fear": 0.02, "sadness": 0.02, "anger": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Micro-Gratitude Inventory", "cat": "Cognitive Reflection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 6,
        "text": "Woke up with an intense headache and feeling irritable at every little email ping.",
        "primary": ["anger", "sadness"],
        "compound": -0.44,
        "probs": {"anger": 0.48, "sadness": 0.32, "fear": 0.12, "joy": 0.04, "love": 0.02, "surprise": 0.02},
        "uncertain": True,
        "recs": [
            {"title": "30-Minute Screen-Free Pause", "cat": "Rest & Restoration", "stat": "accepted"},
            {"title": "Acoustic Stillness & Soundscape", "cat": "Rest & Restoration", "stat": "rejected"},
        ],
    },
    {
        "days_ago": 5,
        "text": "Had a wonderful catch-up call with an old mentor. Left feeling deeply inspired and supported.",
        "primary": ["love", "joy"],
        "compound": 0.88,
        "probs": {"love": 0.58, "joy": 0.36, "surprise": 0.03, "fear": 0.01, "sadness": 0.01, "anger": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Shared Joy Reflection", "cat": "Social Connection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 4,
        "text": "A sudden deadline shift caught us completely off-guard. Scrambling to reprioritize everything.",
        "primary": ["surprise", "fear"],
        "compound": -0.32,
        "probs": {"surprise": 0.50, "fear": 0.35, "anger": 0.08, "sadness": 0.04, "joy": 0.02, "love": 0.01},
        "uncertain": True,
        "recs": [
            {"title": "Box Breathing Pause (4-4-4-4)", "cat": "Mindfulness & Grounding", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 3,
        "text": "Worked late again. My body feels tired and heavy, but my mind is still racing with to-do lists.",
        "primary": ["sadness", "fear"],
        "compound": -0.40,
        "probs": {"sadness": 0.45, "fear": 0.35, "anger": 0.10, "joy": 0.05, "love": 0.03, "surprise": 0.02},
        "uncertain": True,
        "recs": [
            {"title": "Tall Spine & Chest Opening Stretch", "cat": "Physical Movement", "stat": "rejected"},
            {"title": "Acoustic Stillness & Soundscape", "cat": "Rest & Restoration", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 2,
        "text": "Cleared three major blockers today! The engineering team is in high spirits and shipping fast.",
        "primary": ["joy"],
        "compound": 0.82,
        "probs": {"joy": 0.80, "surprise": 0.10, "love": 0.05, "fear": 0.02, "sadness": 0.02, "anger": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Anchoring Personal Joy", "cat": "Cognitive Reflection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 1,
        "text": "Felt grateful for our cozy home during the thunderstorm outside. Enjoyed a quiet cup of chamomile tea.",
        "primary": ["love", "joy"],
        "compound": 0.79,
        "probs": {"love": 0.55, "joy": 0.38, "surprise": 0.03, "fear": 0.02, "sadness": 0.01, "anger": 0.01},
        "uncertain": False,
        "recs": [
            {"title": "Micro-Gratitude Inventory", "cat": "Cognitive Reflection", "stat": "accepted"},
        ],
    },
    {
        "days_ago": 0,
        "text": "Morning reflection: ready for today's milestone review. Focused, calm, and grounded in our preparation.",
        "primary": ["joy"],
        "compound": 0.72,
        "probs": {"joy": 0.65, "love": 0.20, "surprise": 0.05, "fear": 0.05, "sadness": 0.03, "anger": 0.02},
        "uncertain": False,
        "recs": [
            {"title": "Diaphragmatic Breath Reset", "cat": "Mindfulness & Grounding", "stat": "accepted"},
        ],
    },
]


def seed_demo_data():
    print("=" * 60)
    print("SEEDING MOODMENTOR DEMO ACCOUNT & HISTORICAL RECORDS")
    print("=" * 60)

    Base.metadata.create_all(bind=sync_engine)
    session = SessionLocal()

    try:
        # Check if demo user already exists
        user = session.execute(select(User).where(User.email == DEMO_EMAIL.lower())).scalar_one_or_none()
        if user:
            print(f"Purging existing demo user {DEMO_EMAIL} to ensure fresh data...")
            session.delete(user)
            session.commit()

        # Create new demo user
        now = datetime.now(timezone.utc)
        user = User(
            id=uuid.uuid4(),
            email=DEMO_EMAIL.lower(),
            full_name=DEMO_NAME,
            password_hash=hash_password(DEMO_PASSWORD),
            consent_given=True,
            consent_version="1.0",
            consent_timestamp=now - timedelta(days=14),
            is_active=True,
            created_at=now - timedelta(days=14),
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        total_recs = 0
        accepted_recs = 0

        # Seed 14 historical reflections
        for entry in DEMO_ENTRIES:
            entry_time = now - timedelta(days=entry["days_ago"], hours=entry["days_ago"] * 1.5)
            encrypted_text = encrypt_text(entry["text"])

            note = JournalNote(
                id=uuid.uuid4(),
                user_id=user.id,
                encrypted_text=encrypted_text,
                source_type="api",
                char_count=len(entry["text"]),
                created_at=entry_time,
            )
            session.add(note)
            session.flush()

            # Latency simulation: p95 well below 500ms
            latency = {
                "preprocess_ms": 1.2,
                "vader_ms": 2.1,
                "transformer_ms": 42.5,
                "total_ms": 45.8,
            }

            emo_log = EmotionLog(
                id=uuid.uuid4(),
                user_id=user.id,
                note_id=note.id,
                vader_scores={"neg": 0.05, "neu": 0.5, "pos": 0.45, "compound": entry["compound"]},
                emotion_probabilities=entry["probs"],
                primary_emotions=entry["primary"],
                uncertainty_score=0.45 if entry["uncertain"] else 0.18,
                is_uncertain=entry["uncertain"],
                safety_flag=False,
                pipeline_latency_ms=latency,
                created_at=entry_time,
            )
            session.add(emo_log)
            session.flush()

            for rec_meta in entry["recs"]:
                total_recs += 1
                if rec_meta["stat"] == "accepted":
                    accepted_recs += 1

                rec = Recommendation(
                    id=uuid.uuid4(),
                    user_id=user.id,
                    emotion_log_id=emo_log.id,
                    title=rec_meta["title"],
                    category=rec_meta["cat"],
                    description=f"Evidence-informed {rec_meta['cat']} exercise tailored to estimated tone signals.",
                    rationale=f"Selected based on primary emotional tones ({', '.join(entry['primary'])}) and positive user affinity.",
                    status=rec_meta["stat"],
                    feedback_note="Helpful practice" if rec_meta["stat"] == "accepted" else "Skipped for now",
                    responded_at=entry_time + timedelta(minutes=15),
                    created_at=entry_time,
                )
                session.add(rec)

        session.commit()

        acceptance_pct = round((accepted_recs / total_recs) * 100, 1)
        print("\n✅ Successfully seeded demo account:")
        print(f"   Email:    {DEMO_EMAIL}")
        print(f"   Password: {DEMO_PASSWORD}")
        print(f"   Total Reflections: {len(DEMO_ENTRIES)} entries across 14 days")
        print(f"   Total Suggestions: {total_recs} ({accepted_recs} accepted, {total_recs - accepted_recs} rejected)")
        print(f"   Acceptance Rate:   {acceptance_pct}% (Comfortably beats >=75% KPI target)")

    except Exception as exc:
        session.rollback()
        print(f"Error seeding demo data: {exc}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_demo_data()
