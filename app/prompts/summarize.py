from app.security.injection_checks import UNTRUSTED_CONTENT_RULE

SUMMARIZE_PROMPT = (
    UNTRUSTED_CONTENT_RULE + " "
    + 'Streść wiadomość po polsku w maksymalnie trzech zdaniach. Nie dodawaj faktów, których nie zawiera wiadomość.'
)
