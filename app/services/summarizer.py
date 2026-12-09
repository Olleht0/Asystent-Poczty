import re

def _summarize_email(body: str) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", body.strip())
    sentences = [sentence.strip() for sentence in sentences if sentence.strip()]
    if not sentences:
        return "Brak treści do podsumowania."
    if len(sentences) <= 2:
        return " ".join(sentences)
    return " ".join(sentences[:2])