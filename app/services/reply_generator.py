try:
    from app.services.local_model import generate_text
    from app.prompts.reply import REPLY_SYSTEM_PROMPT
except ModuleNotFoundError:
    from services.local_model import generate_text
    from prompts.reply import REPLY_SYSTEM_PROMPT

def generate_reply(email: dict) -> str:
    subject = email.get("subject") or "(Bez tematu)"
    body = email["body"].strip()
    return generate_text(
        REPLY_SYSTEM_PROMPT,
        (
            f"Temat: {subject}\n"
            f"Nadawca: {email.get('sender_email', 'nieznany')}\n"
            f"Treść wiadomości:\n{body}"
        ),
    )