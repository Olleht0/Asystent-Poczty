import re

def _analyze_email(body: str) -> str:
    suspicious_patterns = (
        r"\b(hasło|password|pin|cvv|logowanie)\b",
        r"\b(nagroda|wygrana|przelew|zweryfikuj|pilne)\b",
        r"https?://",
    )
    matches = [
        pattern
        for pattern in suspicious_patterns
        if re.search(pattern, body, flags=re.IGNORECASE)
    ]
    word_count = len(re.findall(r"\b[\w'-]+\b", body, flags=re.UNICODE))
    risk = "wysokie" if len(matches) >= 2 else "umiarkowane" if matches else "niskie"
    return (
        f"Liczba słów: {word_count}\n"
        f"Ocena ryzyka: {risk}\n"
        f"Wykryte sygnały: {len(matches)}"
    )