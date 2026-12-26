import os
import ollama

DEFAULT_MODEL = "llama3.2:3b"

def generate_text(system_prompt: str, user_prompt: str) -> str:
    """Generuje tekst za pomocą lokalnego modelu Ollama."""
    host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    model = os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)

    try:
        client = ollama.Client(host=host)
        response = client.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            options={"temperature": 0.2},
        )
        content = response.message.content
    except Exception as error:
        raise RuntimeError(
            f"Nie udało się połączyć z lokalnym modelem Ollama "
            f"(host: {host}, model: {model})."
        ) from error

    content = content.strip() if content else ""
    if not content:
        raise RuntimeError("Lokalny model Ollama zwrócił pustą odpowiedź.")
    return content