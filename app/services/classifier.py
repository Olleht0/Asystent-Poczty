from app.models.schemas import ClassificationRead
from app.prompts.classify import CLASSIFY_PROMPT
from app.security.input_validation import validate_email_body
from app.services.ollama_client import generate_response


def classify_email(body: str) -> ClassificationRead:
    """Przetwarza treść wiadomości i waliduje wynik zgodnie ze schematem."""
    body = validate_email_body(body)
    # Schemat ogranicza strukturę odpowiedzi; Pydantic sprawdza otrzymane dane.
    response = generate_response(
        system_prompt=CLASSIFY_PROMPT,
        user_prompt=body,
        response_format=ClassificationRead.model_json_schema(),
    )
    return ClassificationRead.model_validate_json(response)
