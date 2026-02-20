"""Data model for RiskEvent. No full message storage."""
from dataclasses import dataclass


@dataclass
class RiskEvent:
    """Privacy-safe event: no full conversation, only summary."""

    event_id: str
    child_id: str
    risk_type: str
    severity: int
    timestamp: str
    channel_type: str
    redacted_summary: str
    model_version: str

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "child_id": self.child_id,
            "risk_type": self.risk_type,
            "severity": self.severity,
            "timestamp": self.timestamp,
            "channel_type": self.channel_type,
            "redacted_summary": self.redacted_summary,
            "model_version": self.model_version,
        }
