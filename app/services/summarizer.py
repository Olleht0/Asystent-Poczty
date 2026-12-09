from app.models.schemas import SummaryRead
from app.prompts.summarize import SUMMARIZE_PROMPT
from app.security.input_validation import validate_email_body
from app.services.ollama_client import generate_response


def summarize_email(body: str) -> SummaryRead:
    """Przetwarza treść wiadomości i waliduje wynik zgodnie ze schematem."""
    body = validate_email_body(body)
    # Schemat ogranicza strukturę odpowiedzi; Pydantic sprawdza otrzymane dane.
    response = generate_response(
        system_prompt=SUMMARIZE_PROMPT,
        user_prompt=body,
        response_format=SummaryRead.model_json_schema(),
    )
    return SummaryRead.model_validate_json(response)
