import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

PASSWORD = "12345678"
API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
EMAILS_FILE = Path(__file__).with_name("sample_emails.json")

def request_json(endpoint: str, payload: dict | None = None, token: str | None = None):
    headers = {"Content-Type": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(
        f"{API_URL}{endpoint}",
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers=headers,
        method="POST" if payload is not None else "GET",
    )
    try:
        with urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        body = error.read().decode("utf-8")
        return error.code, json.loads(body) if body else {}

def email_signature(email: dict[str, str]) -> tuple[str, str, str, str]:
    return (
        email["sender_email"],
        email["recipient_email"],
        email["subject"],
        email["body"],
    )

def main() -> None:
    with EMAILS_FILE.open(encoding="utf-8") as file:
        emails = json.load(file)

    for email in emails:
        if email["recipient_email"] != "test1@email.com":
            raise SystemExit(
                f"Nieoczekiwany odbiorca wiadomości: {email['recipient_email']}"
            )

    status, login = request_json(
        "/auth/login",
        {"email": "test1@email.com", "password": PASSWORD},
    )
    if status != 200:
        raise SystemExit(f"Logowanie odbiorcy nie powiodło się: {login}")

    status, existing_emails = request_json("/emails", token=login["access_token"])
    if status != 200:
        raise SystemExit(f"Nie udało się pobrać wiadomości odbiorcy: {existing_emails}")

    existing = {email_signature(email) for email in existing_emails}
    sender_tokens = {}
    imported = 0

    for email in emails:
        signature = email_signature(email)
        if signature in existing:
            print(f"Pominięto już zaimportowaną wiadomość: {email['subject']}")
            continue

        sender = email["sender_email"]
        if sender not in sender_tokens:
            status, login = request_json(
                "/auth/login",
                {"email": sender, "password": PASSWORD},
            )
            if status != 200:
                raise SystemExit(f"Logowanie nadawcy {sender} nie powiodło się: {login}")
            sender_tokens[sender] = login["access_token"]

        payload = {
            "recipient_email": email["recipient_email"],
            "subject": email["subject"],
            "body": email["body"],
        }
        status, response = request_json(
            "/emails",
            payload,
            token=sender_tokens[sender],
        )
        if status != 201:
            raise SystemExit(
                f"Nie udało się zaimportować wiadomości "
                f"'{email['subject']}': {response}"
            )

        existing.add(signature)
        imported += 1
        print(f"Zaimportowano: {sender} -> {email['recipient_email']}: {email['subject']}")

    print(f"Import zakończony. Dodano {imported} nowych wiadomości.")

if __name__ == "__main__":
    main()