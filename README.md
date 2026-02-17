# Kokoro Companion (こころコンパニオン)

A portfolio-ready LLM chatbot project focused on emotional support, designed to match AI Engineer / Data Scientist job expectations.

This app is a supportive companion, not a medical service. It includes a crisis guardrail and analytics pipeline.

## Why this project fits AI Engineer + Data Scientist roles

- LLM app design with safe prompt orchestration
- NLP-style emotion + intent detection layer
- Safety-first fallback path for high-risk messages
- Backend API engineering with FastAPI
- Data logging to SQLite and analytics endpoint
- Frontend product interface with Streamlit
- Dockerized deployment for reproducibility

## Features

- Chat endpoint powered by Ollama (`llama3.1:8b` by default)
- Safety detection and crisis escalation message
- Conversation logging: session, intent, emotion, risk, latency
- Metrics endpoint (`/metrics`) for dashboarding
- Japanese-inspired web style with English UX
- Mini evaluation script for latency sampling

## Tech Stack (Free)

- Backend: FastAPI
- LLM runtime: Ollama (local, free)
- Frontend: Streamlit
- Storage: SQLite
- Infra: Docker + docker-compose

## Project Structure

```text
app/
  config.py
  db.py
  llm.py
  main.py
  models.py
  safety.py
frontend/
  app.py
scripts/
  init_db.py
  run_eval.py
tests/
  test_safety.py
Dockerfile.backend
Dockerfile.frontend
docker-compose.yml
requirements.txt
.env.example
```

## 1) Local Run (Virtual Environment)

### Prerequisites

- Python 3.12+
- Ollama installed locally

### Setup

```powershell
# from project root
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If `py` is unavailable, use full path:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Pull model in Ollama

```powershell
ollama pull llama3.1:8b
```

### Run backend

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Run frontend (new terminal)

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/app.py --server.port 8501
```

Open:
- Web UI: http://localhost:8501
- API docs: http://localhost:8000/docs

## 2) Docker Run

```powershell
docker compose up --build -d
```

Then pull model inside Ollama container:

```powershell
docker exec -it kokoro-ollama ollama pull llama3.1:8b
```

Open:
- Frontend: http://localhost:8501
- Backend: http://localhost:8000/docs

Stop:

```powershell
docker compose down
```

## API

### `POST /chat`

Request:

```json
{
  "session_id": "demo-session",
  "message": "I feel anxious about tomorrow"
}
```

Response:

```json
{
  "reply": "...",
  "emotion": "anxious",
  "intent": "support",
  "risk_level": "low",
  "needs_human_help": false
}
```

### `GET /metrics`

Returns total message count, crisis flags, average latency, and top emotions.

## Testing

```powershell
pytest -q
```

## Safety Notes

- This project does not provide diagnosis or treatment.
- If high-risk language is detected, the chatbot returns crisis resources (U.S. 988 / emergency 911 guidance).
- Add your local country hotline references if deploying internationally.

## Portfolio Tips (for your CV)

You can describe this project as:

- "Built a safety-aware LLM chatbot (FastAPI + Ollama + Streamlit) with emotion/intent detection and analytics pipeline."
- "Implemented crisis guardrails, latency tracking, and dashboard metrics for model behavior observability."
- "Containerized end-to-end stack with Docker Compose for reproducible deployment."

Arigatou for building responsibly. Ganbatte.
