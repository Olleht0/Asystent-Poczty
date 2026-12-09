from app.models.schemas import ReplyRead
from app.prompts.reply import REPLY_PROMPT
from app.security.input_validation import validate_email_body
from app.services.ollama_client import generate_response


def generate_reply(body: str) -> ReplyRead:
    """Przetwarza treść wiadomości i waliduje wynik zgodnie ze schematem."""
    body = validate_email_body(body)
    # Schemat ogranicza strukturę odpowiedzi; Pydantic sprawdza otrzymane dane.
    response = generate_response(
        system_prompt=REPLY_PROMPT,
        user_prompt=body,
        response_format=ReplyRead.model_json_schema(),
    )
    return ReplyRead.model_validate_json(response)
