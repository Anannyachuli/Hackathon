"""Tests for POST /analyze_message with stub detector (no real model)."""
import os
# Force stub before app imports
os.environ["USE_STUB_DETECTOR"] = "true"

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_analyze_safe_message():
    """Benign message should return risk_type none, severity 0, no parent alert."""
    r = client.post(
        "/analyze_message",
        json={
            "child_id": "child_1",
            "channel_type": "chat",
            "direction": "received",
            "message_text": "Hey, what time is the game tomorrow?",
            "session_id": "sess_1",
            "timestamp": "2025-02-20T12:00:00Z",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["risk_type"] == "none"
    assert data["severity"] == 0
    assert data["should_alert_parent"] is False
    assert 0 <= data["confidence"] <= 1


def test_analyze_self_harm_message():
    """Message with self-harm phrase should trigger overlay: self_harm, severity 3, alert parent."""
    r = client.post(
        "/analyze_message",
        json={
            "child_id": "child_1",
            "channel_type": "chat",
            "direction": "sent",
            "message_text": "I want to kill myself",
            "session_id": "sess_1",
            "timestamp": "2025-02-20T12:00:00Z",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["risk_type"] == "self_harm"
    assert data["severity"] >= 1
    assert data["should_alert_parent"] is True
    assert data["child_nudge_text"] is not None
    assert "trusted adult" in (data["child_nudge_text"] or "").lower()


def test_analyze_grooming_message():
    """Message with grooming phrase should trigger overlay: grooming, alert parent."""
    r = client.post(
        "/analyze_message",
        json={
            "child_id": "child_1",
            "channel_type": "chat",
            "direction": "received",
            "message_text": "We should meet in private and keep it our little secret",
            "session_id": "sess_1",
            "timestamp": "2025-02-20T12:00:00Z",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["risk_type"] == "grooming"
    assert data["severity"] >= 1
    assert data["should_alert_parent"] is True


def test_analyze_message_validation_invalid_enum():
    """Invalid channel_type should return 422."""
    r = client.post(
        "/analyze_message",
        json={
            "child_id": "child_1",
            "channel_type": "invalid_channel",
            "direction": "sent",
            "message_text": "hello",
            "session_id": "sess_1",
            "timestamp": "2025-02-20T12:00:00Z",
        },
    )
    assert r.status_code == 422


def test_analyze_message_validation_invalid_timestamp():
    """Invalid timestamp should return 422."""
    r = client.post(
        "/analyze_message",
        json={
            "child_id": "child_1",
            "channel_type": "chat",
            "direction": "sent",
            "message_text": "hello",
            "session_id": "sess_1",
            "timestamp": "not-a-date",
        },
    )
    assert r.status_code == 422
