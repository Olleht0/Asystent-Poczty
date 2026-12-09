import re

def generate_reply(email: dict) -> str:
    body = email["body"].strip()
    first_sentence = re.split(r"[.!?]", body)[0].strip()
    subject_hint = f" w odniesieniu do: „{first_sentence}”" if first_sentence else ""
    return (
        "Dzień dobry,\n\n"
        f"Dziękuję za wiadomość{subject_hint}. Przeanalizowałem treść i odpowiadam "
        "najkrócej, jak to możliwe.\n\n"
        "Pozdrawiam"
    )