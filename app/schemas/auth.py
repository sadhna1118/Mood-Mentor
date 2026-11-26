"""Authentication and user schemas with Pydantic v2 validation."""
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.security.passwords import validate_password_strength


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=10, max_length=128)
    consent_given: bool = Field(..., description="Explicit user consent required for sensitive text processing.")
    consent_version: str = Field(default="1.0")

    @field_validator("consent_given")
    @classmethod
    def validate_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Explicit consent is required to register and use MoodMentor.")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        valid, msg = validate_password_strength(v)
        if not valid:
            raise ValueError(msg)
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    consent_given: bool
    consent_version: str
    consent_timestamp: datetime
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ConsentUpdateRequest(BaseModel):
    consent_given: bool
    consent_version: Optional[str] = "1.0"
