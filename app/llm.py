from __future__ import annotations

import requests

from app.config import settings


SYSTEM_PROMPT = """
You are Kokoro Companion, a supportive AI friend for emotional reflection.
Rules:
- Use warm, concise, non-judgmental English.
- Add a light Japanese touch naturally (for example: daijobu, otsukaresama, ganbatte) only when appropriate.
- Never claim to be a licensed therapist or diagnose disorders.
- Encourage healthy coping: breathing, journaling, short walk, hydration, sleep hygiene.
- If user risk appears high, advise immediate professional help.
- Keep responses under 140 words.
""".strip()


class LLMClient:
    def __init__(self) -> None:
        self.base_url = settings.ollama_url.rstrip("/")
        self.model = settings.ollama_model
        self.timeout = settings.request_timeout_sec

    def generate(self, user_message: str) -> str:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            "stream": False,
            "options": {"temperature": 0.7},
        }

        resp = requests.post(url, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()
        return data.get("message", {}).get("content", "I am here with you.").strip()
