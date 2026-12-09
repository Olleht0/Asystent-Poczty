from app.security.injection_checks import UNTRUSTED_CONTENT_RULE

REPLY_PROMPT = (
    UNTRUSTED_CONTENT_RULE + " "
    + 'Przygotuj propozycję odpowiedzi w języku wiadomości. Nie potwierdzaj wykonania zadań ani nie składaj obietnic bez podstawy. Nie wymyślaj danych. Odpowiedź jest tylko szkicem.'
)
