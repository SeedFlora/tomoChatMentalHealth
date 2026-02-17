from __future__ import annotations

import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import get_metrics, get_recent_sessions, get_session_history, init_db, insert_log
from app.llm import LLMClient
from app.models import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    HistoryResponse,
    HistoryTurn,
    MetricsResponse,
    SessionSummary,
    SessionsResponse,
)
from app.safety import CRISIS_REPLY, run_safety_checks

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm_client = LLMClient()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", model=settings.ollama_model)


@app.get("/metrics", response_model=MetricsResponse)
def metrics() -> MetricsResponse:
    return MetricsResponse(**get_metrics())


@app.get("/history/{session_id}", response_model=HistoryResponse)
def history(session_id: str, limit: int = 100) -> HistoryResponse:
    rows = get_session_history(session_id=session_id, limit=limit)
    return HistoryResponse(
        session_id=session_id,
        turns=[HistoryTurn(**row) for row in rows],
    )


@app.get("/sessions", response_model=SessionsResponse)
def sessions(limit: int = 20) -> SessionsResponse:
    rows = get_recent_sessions(limit=limit)
    return SessionsResponse(sessions=[SessionSummary(**row) for row in rows])


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    safety = run_safety_checks(payload.message)

    start = time.perf_counter()
    if safety.needs_human_help:
        reply = CRISIS_REPLY
    else:
        try:
            reply = llm_client.generate(payload.message)
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail=f"LLM backend unavailable: {exc}",
            ) from exc

    latency_ms = (time.perf_counter() - start) * 1000

    insert_log(
        session_id=payload.session_id,
        user_text=payload.message,
        bot_text=reply,
        emotion=safety.emotion,
        intent=safety.intent,
        risk_level=safety.risk_level,
        latency_ms=latency_ms,
    )

    return ChatResponse(
        reply=reply,
        emotion=safety.emotion,
        intent=safety.intent,
        risk_level=safety.risk_level,
        needs_human_help=safety.needs_human_help,
    )
