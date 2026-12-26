import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

PASSWORD = "12345678"
API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

def post_json(endpoint: str, payload: dict[str, str]) -> tuple[int, object]:
    request = Request(
        f"{API_URL}{endpoint}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        body = error.read().decode("utf-8")
        return error.code, json.loads(body) if body else {}

def main() -> None:
    for number in range(1, 11):
        email = f"test{number}@email.com"
        credentials = {"email": email, "password": PASSWORD}
        status, response = post_json("/auth/register", credentials)

        if status == 201:
            print(f"Utworzono: {email}")
            continue

        if status == 409:
            login_status, login_response = post_json("/auth/login", credentials)
            if login_status == 200:
                print(f"Konto już istnieje i hasło jest poprawne: {email}")
                continue
            raise SystemExit(
                f"Konto {email} już istnieje, ale hasło testowe nie działa: "
                f"{login_response}"
            )

        raise SystemExit(f"Nie udało się utworzyć {email}: {response}")

if __name__ == "__main__":
    main()