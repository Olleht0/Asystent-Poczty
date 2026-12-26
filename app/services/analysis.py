try:
    from app.services.local_model import generate_text
    from app.prompts.classify import CLASSIFY_SYSTEM_PROMPT
    from app.prompts.summarize import SUMMARIZE_SYSTEM_PROMPT
except ModuleNotFoundError:
    from services.local_model import generate_text
    from prompts.classify import CLASSIFY_SYSTEM_PROMPT
    from prompts.summarize import SUMMARIZE_SYSTEM_PROMPT

TASK_EXTRACTION_SYSTEM_PROMPT = """Jesteś asystentem wyodrębniającym zadania z wiadomości e-mail po polsku.
Zwróć tylko konkretne zadania do wykonania, po jednym w wierszu.
Każdy wiersz zaczynaj od myślnika.
Jeśli wiadomość nie zawiera żadnego zadania, zwróć dokładnie: Brak zadań.
Nie wymyślaj terminów ani zobowiązań."""

def analyze_email(body: str) -> str:
    return generate_text(
        CLASSIFY_SYSTEM_PROMPT,
        f"Przeanalizuj poniższą wiadomość e-mail:\n\n{body}",
    )

def summarize_email(body: str) -> str:
    return generate_text(
        SUMMARIZE_SYSTEM_PROMPT,
        f"Podsumuj poniższą wiadomość e-mail:\n\n{body}",
    )

def extract_tasks(body: str) -> str:
    return generate_text(
        TASK_EXTRACTION_SYSTEM_PROMPT,
        f"Wyodrębnij zadania z poniższej wiadomości e-mail:\n\n{body}",
    )