from datetime import date

from app.models.schemas import AnalysisRead
from app.services.classifier import classify_email
from app.services.summarizer import summarize_email
from app.services.task_extractor import extract_tasks


def analyze_email(email_id: int, body: str, received_at: date) -> AnalysisRead:
    """Łączy klasyfikację, streszczenie i ekstrakcję zadań wiadomości."""
    classification = classify_email(body)
    summary = summarize_email(body)
    tasks = extract_tasks(body, received_at)

    return AnalysisRead(
        email_id=email_id,
        **classification.model_dump(),
        summary=summary.summary,
        tasks=tasks.tasks,
    )
