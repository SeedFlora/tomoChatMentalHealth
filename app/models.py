from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=3, max_length=128)
    message: str = Field(..., min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    reply: str
    emotion: str
    intent: str
    risk_level: str
    needs_human_help: bool


class HealthResponse(BaseModel):
    status: str
    model: str


class MetricsResponse(BaseModel):
    total_messages: int
    crisis_count: int
    avg_latency_ms: float
    top_emotions: dict[str, int]


class HistoryTurn(BaseModel):
    ts: str
    user_text: str
    bot_text: str
    emotion: str
    intent: str
    risk_level: str


class HistoryResponse(BaseModel):
    session_id: str
    turns: list[HistoryTurn]


class SessionSummary(BaseModel):
    session_id: str
    title: str
    turns: int
    last_ts: str


class SessionsResponse(BaseModel):
    sessions: list[SessionSummary]
