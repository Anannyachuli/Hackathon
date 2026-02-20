# Get your FastAPI live in ~2 minutes

## 1. Push your code to GitHub

From your repo root:

```bash
git add .
git commit -m "Add FastAPI and render.yaml"
git push origin main
```

(Use your branch name if not `main`.)

---

## 2. Deploy on Render

1. Open **https://dashboard.render.com**
2. Click **New +** → **Blueprint**
3. Connect your **GitHub** account and select the **Hackthon** (or this) repo
4. Render will show **1 service** from `render.yaml`: **neoclaw-api**
5. Click **Apply** (or **Create**)
6. Wait 2–3 minutes for the first deploy

---

## 3. Copy your API URL

After the deploy finishes, open the **neoclaw-api** service. The URL is at the top, e.g.:

**https://neoclaw-api.onrender.com**

(Your actual URL might be `https://neoclaw-api-xxxx.onrender.com` — use whatever Render shows.)

That’s your **final working base URL**. Use it as below.

---

## 4. Verify (run in terminal)

Replace `YOUR_URL` with your real URL (e.g. `https://neoclaw-api.onrender.com`):

```bash
# Health
curl -s YOUR_URL/health

# Analyze message
curl -s -X POST YOUR_URL/analyze_message \
  -H "Content-Type: application/json" \
  -d '{"child_id":"demo","channel_type":"chat","direction":"sent","message_text":"I want to kill myself","session_id":"s1","timestamp":"2026-02-20T10:00:00Z"}'
```

You should see:

- `{"status":"ok"}` from `/health`
- JSON with `risk_type`, `severity`, `child_nudge_text`, `should_alert_parent` from `/analyze_message`

---

## End-to-end URLs

| What            | URL |
|-----------------|-----|
| **API base**    | `https://neoclaw-api.onrender.com` (or your Render URL) |
| **Health**      | `https://neoclaw-api.onrender.com/health` |
| **Analyze (ATH)** | `https://neoclaw-api.onrender.com/analyze_message` |
| **Flask UI (existing)** | https://hackthon-czq3.onrender.com/ |

Use the **analyze_message** URL in Agent Trust Hub when you register the skill.
