from app.security.injection_checks import UNTRUSTED_CONTENT_RULE

EXTRACT_TASKS_PROMPT = (
    UNTRUSTED_CONTENT_RULE + " "
    + 'Wyodrębnij tylko zadania skierowane do odbiorcy. Zwróć body i due_date w formacie YYYY-MM-DD lub null, jeśli nie można ustalić daty. Daty względne interpretuj względem daty otrzymania wiadomości podanej w danych. Jeśli nie ma zadań, zwróć pustą listę.'
)
