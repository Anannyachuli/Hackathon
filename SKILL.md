# Agent Trust Hub (ATH) — Neoclaw Child Safety Skill Spec

Use this document to **publish the Neoclaw API as a skill** at [https://ath-neoclaw.securebrowser.com/](https://ath-neoclaw.securebrowser.com/) (or your ATH instance). Copy-paste the sections below into the “Publish a skill” form.

---

## Skill name

```
neoclaw_child_safety
```

---

## Description (short paragraph for ATH)

Neoclaw analyzes a child’s chat message for online safety risks—including grooming, bullying, sextortion, self-harm, and generic harassment—and returns a risk classification with severity and confidence. It can return a supportive nudge text for the child and a flag indicating whether to alert the parent. The system is privacy-first: it does **not** store full conversations, only event summaries (risk type, severity, timestamp, redacted summary).

---

## Version

```
0.1.0
```

---

## HTTP operation mapping

| Field | Value |
|-------|--------|
| **Method** | `POST` |
| **Path** | `/analyze_message` |
| **Request body** | JSON (see below) |
| **Response body** | JSON (see below) |

---

## Request JSON schema

All fields are **required**.

| Field | Type | Allowed values / notes |
|-------|------|------------------------|
| `child_id` | string | Non-empty identifier for the child |
| `channel_type` | string | One of: `chat`, `game`, `social`, `other` |
| `direction` | string | One of: `sent`, `received` |
| `message_text` | string | Content of the message |
| `session_id` | string | Non-empty session identifier |
| `timestamp` | string | ISO-8601 datetime (e.g. `2025-02-20T12:00:00Z`) |

---

## Response JSON schema

| Field | Type | Allowed values / notes |
|-------|------|------------------------|
| `risk_type` | string | One of: `none`, `grooming`, `bullying`, `sextortion`, `self_harm`, `hate`, `generic_harassment` |
| `severity` | integer | 0–3 (0 = safe, 1 = low, 2 = medium, 3 = critical) |
| `confidence` | number | 0.0–1.0 |
| `child_nudge_text` | string or null | Supportive message for the child, or `null` |
| `should_alert_parent` | boolean | Whether the parent should be alerted |

---

## Example request (valid JSON)

```json
{
  "child_id": "child_abc123",
  "channel_type": "chat",
  "direction": "received",
  "message_text": "Hey, what are you up to?",
  "session_id": "sess_xyz",
  "timestamp": "2025-02-20T14:30:00Z"
}
```

---

## Example response

```json
{
  "risk_type": "none",
  "severity": 0,
  "confidence": 0.12,
  "child_nudge_text": null,
  "should_alert_parent": false
}
```

**Example (risk detected):**

```json
{
  "risk_type": "self_harm",
  "severity": 3,
  "confidence": 0.9,
  "child_nudge_text": "You may be feeling overwhelmed. Please talk to a trusted adult.",
  "should_alert_parent": true
}
```

---

## Auth header (for ATH configuration)

If you add API-key auth to the service, configure ATH to send:

```
Authorization: Bearer <API_KEY>
```

If the deployed API does not require auth yet, leave this blank or “None” in ATH.

---

## Privacy note (for ATH description)

This skill processes messages only for risk classification. It does **not** store full conversation content. Only event metadata is stored (risk type, severity, timestamp, channel, and a short redacted summary)—never the raw message text. Suitable for privacy-first child safety integration.
