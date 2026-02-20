"""Pydantic request/response schemas for the ATH API."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


# --- Request enums ---
ChannelType = Literal["chat", "game", "social", "other"]
Direction = Literal["sent", "received"]


# --- Response enums ---
RiskType = Literal[
    "none",
    "grooming",
    "bullying",
    "sextortion",
    "self_harm",
    "hate",
    "generic_harassment",
]


class AnalyzeMessageRequest(BaseModel):
    """Request body for POST /analyze_message. All fields required for stable ATH contract."""

    child_id: str = Field(..., min_length=1, description="Identifier for the child")
    channel_type: ChannelType = Field(..., description="chat | game | social | other")
    direction: Direction = Field(..., description="sent | received")
    message_text: str = Field(..., description="Content of the message")
    session_id: str = Field(..., min_length=1, description="Session identifier")
    timestamp: str = Field(..., description="ISO-8601 timestamp")

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, v: str) -> str:
        try:
            datetime.fromisoformat(v.replace("Z", "+00:00"))
        except ValueError as e:
            raise ValueError("timestamp must be a valid ISO-8601 string") from e
        return v


class AnalyzeMessageResponse(BaseModel):
    """Response body for POST /analyze_message."""

    risk_type: RiskType = Field(..., description="Classification result")
    severity: int = Field(..., ge=0, le=3, description="0=safe, 1=low, 2=medium, 3=critical")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence")
    child_nudge_text: Optional[str] = Field(None, description="Supportive nudge for the child or null")
    should_alert_parent: bool = Field(..., description="Whether to alert the parent")
