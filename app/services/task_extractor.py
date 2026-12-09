from datetime import date

from app.models.schemas import TaskExtractionRead
from app.prompts.extract_tasks import EXTRACT_TASKS_PROMPT
from app.security.input_validation import validate_email_body
from app.services.ollama_client import generate_response


def extract_tasks(body: str, received_at: date) -> TaskExtractionRead:
    """Przetwarza treść wiadomości i waliduje wynik zgodnie ze schematem."""
    body = validate_email_body(body)
    # Schemat ogranicza strukturę odpowiedzi; Pydantic sprawdza otrzymane dane.
    response = generate_response(
        system_prompt=EXTRACT_TASKS_PROMPT,
        user_prompt=f"Data otrzymania: {received_at.isoformat()}\nTreść wiadomości:\n{body}",
        response_format=TaskExtractionRead.model_json_schema(),
    )
    return TaskExtractionRead.model_validate_json(response)
