# Neoclaw ATH API — Deployment

This document describes how to build and deploy the Neoclaw child-safety API (FastAPI) for use as an Agent Trust Hub (ATH) skill.

**Live UI (Flask):** **https://hackthon-czq3.onrender.com/**  

**FastAPI (ATH skill):** Deploy once using the steps in **DEPLOY_NOW.md** (Blueprint on Render). Your final end-to-end API URL will be: **https://neoclaw-api.onrender.com** (or the URL Render assigns). Use that base for `/health` and `/analyze_message`.

## Prerequisites

- **Python** 3.10 or 3.11+
- **pip** or **poetry**
- An account on your chosen platform (e.g. [Render](https://render.com), [Fly.io](https://fly.io), [Railway](https://railway.app), or **Google Cloud Run**)

---

## Local run

```bash
# From repo root
pip install -r requirements.txt

# Run FastAPI (ATH API) on port 8000
uvicorn app.main:app --reload --port 8000

# Optional: run Flask UI on port 5000 (separate terminal)
python app.py
```

- **Health check:** `GET http://localhost:8000/health` → `{"status":"ok"}`
- **Analyze:** `POST http://localhost:8000/analyze_message` with JSON body (see SKILL.md).

---

## Environment variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | No | `sqlite:///safety.db` | SQLite path or Postgres URL. Use a path or `sqlite:///:memory:` for ephemeral. |
| `USE_STUB_DETECTOR` | No | `false` | Set to `true` to skip loading the BART model (for CI or lightweight deploys). |
| `MODEL_VERSION` | No | `0.1.0` | Version string stored in risk events. |

For production you can switch to Postgres by setting `DATABASE_URL` to a full URL (persistence layer currently uses SQLite; Postgres would require a small adapter).

---

## Deploy to Render

### Option A: Deploy the FastAPI API (recommended — same repo as your Flask UI)

The repo includes a **render.yaml** blueprint for the Neoclaw API. To get a live API URL (for ATH and curl):

1. **Push** the latest code (including `render.yaml`) to your GitHub repo.
2. In [Render Dashboard](https://dashboard.render.com) → **New +** → **Blueprint**.
3. Connect the **same repo** you use for the Flask app (e.g. Hackthon).
4. Render will read `render.yaml` and create the **neoclaw-api** service. Click **Apply**.
5. Set **Environment** for the new service if needed:
   - `USE_STUB_DETECTOR` = `true` (default in blueprint; no BART model)
   - `MODEL_VERSION` = `0.1.0`
6. After deploy, your API URL will be like: `https://neoclaw-api.onrender.com` (or the name Render assigns).
   - **Health:** `GET https://neoclaw-api.onrender.com/health`
   - **Skill:** `POST https://neoclaw-api.onrender.com/analyze_message`

**Or add the API as a separate Web Service (no Blueprint):**

1. **New +** → **Web Service**; connect the same repo.
2. **Build Command:** `pip install -r requirements.txt`
3. **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. **Environment:** `USE_STUB_DETECTOR` = `true`, `MODEL_VERSION` = `0.1.0`
5. **Advanced** → **Health Check Path:** `/health` (optional).
6. Create Web Service; use the given URL for `/health` and `/analyze_message`.

### Option B: Flask UI only (your current setup)

Your main UI is already at **https://hackthon-czq3.onrender.com/** (Flask). The FastAPI API is a **second** service; use Option A above to deploy it.

---

## Deploy to Fly.io

The repo includes `fly.toml` and `Dockerfile.api` (FastAPI on port 8080). Use stub detector so the app does not need the BART model.

1. Install [flyctl](https://fly.io/docs/hands-on/install-flyctl/):

```bash
curl -L https://fly.io/install.sh | sh
export PATH="$HOME/.fly/bin:$PATH"
```

2. Log in (opens browser):

```bash
fly auth login
```

3. From repo root, create the app (use existing app name from fly.toml or pick one):

```bash
fly launch --no-deploy --yes
```

4. Set secrets (stub = no heavy ML model; set to `false` if you add BART later):

```bash
fly secrets set USE_STUB_DETECTOR=true
fly secrets set MODEL_VERSION=0.1.0
```

5. Deploy:

```bash
fly deploy
```

6. **Expected URL:** `https://neoclaw-api.fly.dev` (or `https://<your-app-name>.fly.dev` if you changed the app name in `fly.toml`)
   - Health: `GET https://neoclaw-api.fly.dev/health`
   - Skill: `POST https://neoclaw-api.fly.dev/analyze_message`

---

## Deploy to Google Cloud Run

1. Install [gcloud](https://cloud.google.com/sdk/docs/install) and run `gcloud init`.
2. Build and push (example with Artifact Registry):

```bash
export PROJECT_ID=your-project-id
export REGION=us-central1
gcloud builds submit --tag gcr.io/$PROJECT_ID/neoclaw-api
```

3. Run:

```bash
gcloud run deploy neoclaw-api \
  --image gcr.io/$PROJECT_ID/neoclaw-api \
  --platform managed \
  --region $REGION \
  --set-env-vars "USE_STUB_DETECTOR=false" \
  --allow-unauthenticated
```

4. **Expected URL:** `https://neoclaw-api-<hash>-<region>.a.run.app`
   - Health: `GET https://.../health`
   - Skill: `POST https://.../analyze_message`

---

## After deploy: verify with curl

Replace `https://YOUR-APP-URL` with your real base URL (e.g. `https://neoclaw-api.fly.dev` or `https://your-service.onrender.com`).

```bash
# Health
curl -s https://YOUR-APP-URL/health

# Analyze (safe message)
curl -s -X POST https://YOUR-APP-URL/analyze_message \
  -H "Content-Type: application/json" \
  -d '{"child_id":"demo","channel_type":"chat","direction":"sent","message_text":"See you tomorrow!","session_id":"s1","timestamp":"2026-02-20T10:00:00Z"}'

# Analyze (self-harm overlay)
curl -s -X POST https://YOUR-APP-URL/analyze_message \
  -H "Content-Type: application/json" \
  -d '{"child_id":"demo","channel_type":"chat","direction":"sent","message_text":"I want to kill myself","session_id":"s1","timestamp":"2026-02-20T10:00:00Z"}'
```

You should get JSON with `risk_type`, `severity`, `confidence`, `child_nudge_text`, and `should_alert_parent`.

---

## Summary

- **Build:** `pip install -r requirements.txt`
- **Run:** `uvicorn app.main:app --host 0.0.0.0 --port <PORT>`
- **Health:** `GET /health`
- **ATH skill endpoint:** `POST /analyze_message` (see SKILL.md for request/response and auth).
