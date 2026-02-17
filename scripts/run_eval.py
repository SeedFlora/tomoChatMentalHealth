from __future__ import annotations

import json
import time
import uuid

import requests

API_URL = "http://localhost:8000"

SAMPLES = [
    "I feel anxious before work meetings.",
    "I just want someone to listen, I feel tired.",
    "What should I do when I cannot sleep?",
]


def main() -> None:
    session_id = str(uuid.uuid4())
    latencies = []

    for text in SAMPLES:
        start = time.perf_counter()
        resp = requests.post(
            f"{API_URL}/chat",
            json={"session_id": session_id, "message": text},
            timeout=90,
        )
        resp.raise_for_status()
        latencies.append((time.perf_counter() - start) * 1000)

    result = {
        "samples": len(SAMPLES),
        "avg_latency_ms": sum(latencies) / len(latencies),
        "max_latency_ms": max(latencies),
        "min_latency_ms": min(latencies),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
