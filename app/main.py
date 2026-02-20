"""
FastAPI app for Neoclaw ATH skill: POST /analyze_message, GET /health.
"""
import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.persistence import init_db, store_event
from app.risk_detection import analyze_message
from app.schemas import AnalyzeMessageRequest, AnalyzeMessageResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Neoclaw Child Safety API",
    description="ATH skill: analyze child chat messages for safety risks; returns classification and optional nudge.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())[:8]
    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze_message", response_model=AnalyzeMessageResponse)
def post_analyze_message(body: AnalyzeMessageRequest):
    result = analyze_message(
        child_id=body.child_id,
        channel_type=body.channel_type,
        direction=body.direction,
        message_text=body.message_text,
        session_id=body.session_id,
        timestamp=body.timestamp,
    )
    if result["severity"] > 0:
        store_event(
            child_id=body.child_id,
            risk_type=result["risk_type"],
            severity=result["severity"],
            timestamp=body.timestamp,
            channel_type=body.channel_type,
            redacted_summary=result["_redacted_summary"],
            model_version=result["_model_version"],
        )
    return AnalyzeMessageResponse(
        risk_type=result["risk_type"],
        severity=result["severity"],
        confidence=result["confidence"],
        child_nudge_text=result["child_nudge_text"],
        should_alert_parent=result["should_alert_parent"],
    )


@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", None) or str(uuid.uuid4())[:8]
    logger.exception("Request %s failed: %s", request_id, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
    )
