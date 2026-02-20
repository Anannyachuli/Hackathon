from datetime import datetime

from flask import Flask, request, jsonify, render_template

from app.risk_detection import analyze_message

app = Flask(__name__)

# Map ATH risk_type back to legacy category for UI/parent dashboard
RISK_TYPE_TO_CATEGORY = {
    "none": "safe conversation",
    "grooming": "online grooming",
    "bullying": "cyberbullying victim",
    "sextortion": "sextortion",
    "self_harm": "self harm",
    "hate": "emotional distress",
    "generic_harassment": "emotional distress",
}

def _severity_to_risk_level(severity: int) -> str:
    if severity == 0:
        return "SAFE"
    if severity == 1:
        return "MEDIUM"
    return "HIGH"

# store only alert metadata (privacy safe)
alerts = []


# ---------------- CHILD DEVICE PAGE ----------------
@app.route("/")
def home():
    return render_template("child.html")


# ---------------- API FOR YOUR UI ----------------
@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data = request.json or {}
    text = data.get("text", "")
    sender = data.get("sender", "")

    direction = "sent" if sender == "child" else "received"
    result = analyze_message(
        child_id="legacy_ui",
        channel_type="chat",
        direction=direction,
        message_text=text,
        session_id="session",
        timestamp=datetime.utcnow().isoformat() + "Z",
    )

    category = RISK_TYPE_TO_CATEGORY.get(result["risk_type"], "safe conversation")
    risk_level = _severity_to_risk_level(result["severity"])
    nudge = result["child_nudge_text"] or ""

    if result["should_alert_parent"]:
        alerts.append({
            "sender": sender,
            "category": category,
            "risk": risk_level,
            "time": datetime.now().strftime("%H:%M:%S"),
        })

    return jsonify({
        "risk_level": risk_level.lower() if risk_level == "SAFE" else risk_level,
        "category": category,
        "nudge": nudge,
        "explanation": f"{category} detected",
    })


# ---------------- PARENT DASHBOARD ----------------
@app.route("/parent")
def parent():
    return render_template("parent.html", alerts=alerts)


if __name__ == "__main__":
    app.run(debug=True)
