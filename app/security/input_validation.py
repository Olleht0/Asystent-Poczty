def validate_email_body(body: str) -> str:
    """Sprawdza treść wiadomości zgodnie z ograniczeniem EmailCreate."""
    if not body.strip() or len(body) > 20000:
        raise ValueError("Niepoprawna długość treści wiadomości")
    return body
