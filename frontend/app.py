from __future__ import annotations

import os
import uuid
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"


def _resolve_api_url() -> str:
    env_url = os.getenv("API_URL")
    if env_url:
        return env_url
    try:
        return st.secrets["API_URL"]
    except Exception:
        return "http://localhost:8000"


def _render_svg(path: Path, max_width: str = "100%") -> None:
    if not path.exists():
        return
    svg = path.read_text(encoding="utf-8")
    st.markdown(
        f'<div style="width:{max_width}; margin:auto;">{svg}</div>',
        unsafe_allow_html=True,
    )


API_URL = _resolve_api_url()


def _safe_get_json(url: str) -> dict | None:
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def _fetch_recent_sessions(limit: int = 20) -> list[dict]:
    data = _safe_get_json(f"{API_URL}/sessions?limit={limit}")
    if not data:
        return []
    return data.get("sessions", [])


def _fetch_history(session_id: str, limit: int = 100) -> list[tuple[str, str]]:
    data = _safe_get_json(f"{API_URL}/history/{session_id}?limit={limit}")
    if not data:
        return []
    rows = data.get("turns", [])
    messages: list[tuple[str, str]] = []
    for row in rows:
        tag = (
            f"emotion: {row.get('emotion', 'neutral')} | "
            f"intent: {row.get('intent', 'support')} | "
            f"risk: {row.get('risk_level', 'low')}"
        )
        messages.append(("user", row.get("user_text", "")))
        messages.append(("assistant", f"{row.get('bot_text', '')}\n\n_{tag}_"))
    return messages


def _session_label(session_id: str, sessions: list[dict]) -> str:
    if session_id == "Current chat":
        return session_id
    for session in sessions:
        if session["session_id"] == session_id:
            title = session.get("title", "Untitled chat").strip() or "Untitled chat"
            return f"{title} ({session['turns']} turns)"
    return session_id


st.set_page_config(page_title="Kokoro Companion", page_icon="🌸", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@500;700&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap');

    :root {
      --bg: #f6f1e8;
      --ink: #1d2b2b;
      --muted: #586565;
      --accent: #b84535;
      --paper: #fffdf8;
      --line: #ddcfba;
      --soft: #e9dfd0;
    }

    .stApp {
      background:
        radial-gradient(circle at 7% 8%, #f9e7d4 0%, transparent 33%),
        radial-gradient(circle at 93% 10%, #f3dbe1 0%, transparent 32%),
        linear-gradient(130deg, #f6f1e8 0%, #efe3d2 100%);
      color: var(--ink);
      font-family: 'Zen Kaku Gothic New', sans-serif;
    }

    h1, h2, h3 {
      font-family: 'Shippori Mincho', serif;
      color: #172424;
      letter-spacing: 0.3px;
    }

    .hero-card {
      border: 1px solid var(--line);
      background: linear-gradient(170deg, #fffefa 0%, #fbf5ea 100%);
      border-radius: 18px;
      padding: 22px;
      box-shadow: 0 10px 28px rgba(55, 41, 18, 0.09);
      animation: rise 450ms ease-out;
    }

    .hero-title {
      font-size: 2rem;
      margin-bottom: 0.3rem;
    }

    .hero-sub {
      color: var(--muted);
      font-size: 1rem;
      line-height: 1.5;
      margin-bottom: 0.5rem;
    }

    .safety-chip {
      display: inline-block;
      border: 1px solid #d8c6ae;
      background: #f8efe2;
      color: #4c4236;
      padding: 6px 10px;
      border-radius: 999px;
      font-size: 0.85rem;
      margin-right: 8px;
      margin-top: 8px;
    }

    @keyframes rise {
      from { transform: translateY(8px); opacity: 0.5; }
      to { transform: translateY(0); opacity: 1; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "loaded_session_id" not in st.session_state:
    st.session_state.loaded_session_id = None

if st.session_state.loaded_session_id != st.session_state.session_id:
    st.session_state.messages = _fetch_history(st.session_state.session_id)
    st.session_state.loaded_session_id = st.session_state.session_id

wave_path = ASSETS_DIR / "sakura_wave.svg"
hero_path = ASSETS_DIR / "hero_doctor.svg"
avatar_path = ASSETS_DIR / "companion_avatar.svg"

_render_svg(wave_path)

hero_left, hero_right = st.columns([1.35, 1])
with hero_left:
    st.markdown(
        """
        <div class="hero-card">
          <div class="hero-title">Kokoro Companion こころコンパニオン</div>
          <div class="hero-sub">
            A gentle AI space for emotional check-ins, reflection, and practical coping steps.<br/>
            Otsukaresama. You are doing your best today.
          </div>
          <span class="safety-chip">Not medical advice</span>
          <span class="safety-chip">Crisis support: 988 (U.S.)</span>
          <span class="safety-chip">Emergency: 911</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hero_right:
    _render_svg(hero_path)

with st.sidebar:
    st.header("Companion")
    _render_svg(avatar_path)
    st.caption("Your AI tomodachi for calm, structured reflection.")

    st.header("Safety 安全")
    st.write("Supportive conversation only, no clinical diagnosis.")
    st.write("If immediate danger: call local emergency services now.")

    st.header("Saved Chats")
    sessions = _fetch_recent_sessions(limit=20)
    if sessions:
        options = ["Current chat"] + [s["session_id"] for s in sessions]
        current_option = (
            st.session_state.session_id
            if st.session_state.session_id in options
            else "Current chat"
        )
        selected = st.selectbox(
            "Load from database",
            options=options,
            index=options.index(current_option),
            format_func=lambda x: _session_label(x, sessions),
        )
        if selected != "Current chat" and selected != st.session_state.session_id:
            st.session_state.session_id = selected
            st.session_state.messages = _fetch_history(selected)
            st.session_state.loaded_session_id = selected
            st.rerun()
    else:
        st.caption("No saved sessions yet.")

    if st.button("Start New Chat"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.loaded_session_id = st.session_state.session_id
        st.rerun()

col_chat, col_metrics = st.columns([2, 1], gap="large")

with col_chat:
    st.subheader("Chat Room 対話")

    for role, text in st.session_state.messages:
        avatar = "🧑‍⚕️" if role == "assistant" else "🧑"
        with st.chat_message(role, avatar=avatar):
            st.write(text)

    prompt = st.chat_input("Share what is on your mind...")
    if prompt:
        st.session_state.messages.append(("user", prompt))
        with st.chat_message("user", avatar="🧑"):
            st.write(prompt)

        try:
            resp = requests.post(
                f"{API_URL}/chat",
                json={"session_id": st.session_state.session_id, "message": prompt},
                timeout=90,
            )
            resp.raise_for_status()
            data = resp.json()
            bot_text = data["reply"]
            tag = f"emotion: {data['emotion']} | intent: {data['intent']} | risk: {data['risk_level']}"

            st.session_state.messages.append(("assistant", bot_text + "\n\n_" + tag + "_"))
            with st.chat_message("assistant", avatar="🧑‍⚕️"):
                st.write(bot_text)
                st.caption(tag)
        except Exception as exc:
            err_text = f"Backend connection issue: {exc}"
            st.session_state.messages.append(("assistant", err_text))
            with st.chat_message("assistant", avatar="🧑‍⚕️"):
                st.error(err_text)

with col_metrics:
    st.subheader("Mini Dashboard")
    try:
        m = requests.get(f"{API_URL}/metrics", timeout=15).json()
        st.metric("Total Messages", m["total_messages"])
        st.metric("Crisis Flags", m["crisis_count"])
        st.metric("Avg Latency (ms)", round(m["avg_latency_ms"], 2))

        if m["top_emotions"]:
            df = pd.DataFrame(
                [{"emotion": k, "count": v} for k, v in m["top_emotions"].items()]
            )
            st.bar_chart(df.set_index("emotion"), use_container_width=True)
        else:
            st.info("No analytics yet. Start chatting first.")
    except Exception:
        st.info("Dashboard unavailable until backend is running.")
