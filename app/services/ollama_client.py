import os

import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "120"))


def generate_response(
    system_prompt: str,
    user_prompt: str,
    response_format: dict | None = None,
) -> str:
    """Wysyła instrukcję i dane do Ollamy, zwraca treść odpowiedzi.

    system_prompt: Instrukcja zadania.
    user_prompt: Dane wejściowe.
    response_format: Opcjonalny schemat JSON odpowiedzi.
    """
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "think": False,
        "options": {"temperature": 0.1},
    }
    if response_format is not None:
        payload["format"] = response_format

    response = requests.post(
        f"{OLLAMA_URL.rstrip('/')}/api/chat",
        json=payload,
        timeout=OLLAMA_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]
