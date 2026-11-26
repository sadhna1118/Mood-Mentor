"""SQLAlchemy domain models for the MoodMentor platform."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Boolean,
    Float,
    Integer,
    Text,
    DateTime,
    ForeignKey,
    JSON,
    TypeDecorator,
    CHAR,
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from app.database import Base


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    Uses PostgreSQL's native UUID type, otherwise uses CHAR(36), storing as stringified hex.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if dialect.name == "postgresql":
            return str(value) if isinstance(value, uuid.UUID) else value
        if not isinstance(value, uuid.UUID):
            return str(uuid.UUID(str(value)))
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if not isinstance(value, uuid.UUID):
            return uuid.UUID(str(value))
        return value


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    consent_given = Column(Boolean, default=True, nullable=False)
    consent_version = Column(String(50), default="1.0", nullable=False)
    consent_timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    # Relationships with strict cascading deletes for Right-to-be-Forgotten compliance
    journal_notes = relationship("JournalNote", back_populates="user", cascade="all, delete-orphan", passive_deletes=True)
    emotion_logs = relationship("EmotionLog", back_populates="user", cascade="all, delete-orphan", passive_deletes=True)
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan", passive_deletes=True)
    generated_reports = relationship("GeneratedReport", back_populates="user", cascade="all, delete-orphan", passive_deletes=True)


class JournalNote(Base):
    __tablename__ = "journal_notes"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    encrypted_text = Column(Text, nullable=False)
    source_type = Column(String(20), default="api", nullable=False)  # 'api' | 'txt' | 'csv'
    char_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="journal_notes")
    emotion_logs = relationship("EmotionLog", back_populates="journal_note", cascade="all, delete-orphan", passive_deletes=True)


class EmotionLog(Base):
    __tablename__ = "emotion_logs"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    note_id = Column(GUID, ForeignKey("journal_notes.id", ondelete="CASCADE"), nullable=True)
    vader_scores = Column(JSON, nullable=False)  # {"neg": float, "neu": float, "pos": float, "compound": float}
    emotion_probabilities = Column(JSON, nullable=False)  # Multi-label probability dictionary
    primary_emotions = Column(JSON, nullable=False)  # Top detected emotion labels list
    uncertainty_score = Column(Float, nullable=False)  # Shannon entropy / margin
    is_uncertain = Column(Boolean, default=False, nullable=False)
    safety_flag = Column(Boolean, default=False, nullable=False)
    pipeline_latency_ms = Column(JSON, nullable=False)  # {"preprocess_ms": float, ...}
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="emotion_logs")
    journal_note = relationship("JournalNote", back_populates="emotion_logs")
    recommendations = relationship("Recommendation", back_populates="emotion_log", cascade="all, delete-orphan", passive_deletes=True)


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    emotion_log_id = Column(GUID, ForeignKey("emotion_logs.id", ondelete="CASCADE"), nullable=True)
    title = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)  # Non-diagnostic wording strictly
    rationale = Column(Text, nullable=False)
    status = Column(String(20), default="pending", nullable=False)  # 'pending' | 'accepted' | 'rejected'
    feedback_note = Column(Text, nullable=True)
    responded_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="recommendations")
    emotion_log = relationship("EmotionLog", back_populates="recommendations")


class GeneratedReport(Base):
    __tablename__ = "generated_reports"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    report_type = Column(String(20), nullable=False)  # 'json' | 'csv' | 'markdown' | 'pdf'
    date_range_start = Column(DateTime(timezone=True), nullable=True)
    date_range_end = Column(DateTime(timezone=True), nullable=True)
    summary_metrics = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="generated_reports")


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    jti = Column(String(100), primary_key=True, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, nullable=True, index=True)
    action = Column(String(100), nullable=False)
    ip_address = Column(String(64), nullable=True)
    status_code = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
