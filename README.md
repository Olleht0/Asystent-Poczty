# Asystent-Poczty

## Wymagania

- Python 3.14 lub nowszy do uruchamiania lokalnego
- Docker Desktop i Docker Compose do uruchamiania w kontenerach

## Uruchamianie lokalne (PowerShell)

W katalogu projektu utwórz i aktywuj środowisko oraz zainstaluj zależności:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

W pierwszym terminalu uruchom API:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

W drugim terminalu, po aktywowaniu tego samego środowiska, uruchom interfejs:

```powershell
.\.venv\Scripts\Activate.ps1
$env:API_URL = "http://127.0.0.1:8000"
streamlit run app/ui/dashboard.py --server.address 127.0.0.1 --server.port 8080
```

Otwórz <http://localhost:8080>. Dokumentacja API jest dostępna pod
<http://localhost:8000/docs>. Lokalna baza SQLite domyślnie znajduje się w pliku
`email_assistant.db` w katalogu projektu.

### Lokalny model Ollama

W osobnym terminalu zainstaluj [Ollama](https://ollama.com/) i pobierz model:

```powershell
ollama pull llama3.2:3b
ollama serve
```

Aplikacja używa domyślnie `http://127.0.0.1:11434` i modelu `llama3.2:3b`.
Możesz zmienić konfigurację przed uruchomieniem interfejsu:

```powershell
$env:OLLAMA_HOST = "http://127.0.0.1:11434"
$env:OLLAMA_MODEL = "llama3.2:3b"
```

Analiza, podsumowanie i generowanie odpowiedzi korzystają z lokalnego modelu.
Jeśli Ollama lub model nie są dostępne, interfejs pokazuje czytelny komunikat
o błędzie zamiast generować sztuczną odpowiedź.

## Uruchamianie w Dockerze

W katalogu projektu uruchom:

```powershell
docker compose up --build -d
docker compose ps
```

Interfejs działa pod <http://localhost:8080>, a API pod <http://localhost:8000>
(dokumentacja: <http://localhost:8000/docs>). Logi można śledzić poleceniami:

```powershell
docker compose logs -f api
docker compose logs -f ui
```

Zatrzymanie kontenerów nie usuwa bazy:

```powershell
docker compose down
```

### Konta testowe

Przy uruchomionym API, z katalogu projektu wykonaj:

```powershell
python test\create_test_accounts.py
```

Skrypt tworzy konta `test1@email.com`–`test10@email.com` z hasłem `12345678`
przez endpoint rejestracji, więc hasła są zapisywane w bazie jako skróty. Jeśli
konto już istnieje, skrypt sprawdza, czy to hasło działa; w przypadku innego
hasła zgłasza błąd i nie zmienia konta. Przy Docker Compose uruchom skrypt na
hoście, gdy kontenery działają: port API `8000` jest wystawiony na hoście.

### Przykładowe wiadomości

Po utworzeniu kont testowych i przy uruchomionym API zaimportuj przykładowe
wiadomości od kont `test2@email.com`–`test10@email.com` do `test1@email.com`:

```powershell
python test\import_sample_emails.py
```

Dane wejściowe znajdują się w `test\sample_emails.json`. Import używa API, więc
działa również z bazą w Dockerze. Możesz ustawić adres API przez zmienną
`API_URL`; ponowne uruchomienie skryptu pomija wiadomości już zaimportowane.

### Sprawdzanie bazy w Dockerze

Baza Compose znajduje się w named volume `email_data`, pod ścieżką
`/data/email_assistant.db` w kontenerze `api`. Listę tabel i adresy użytkowników
można sprawdzić bez instalowania klienta SQLite:

```powershell
docker compose exec api python -c "import sqlite3; db = sqlite3.connect('/data/email_assistant.db'); print(db.execute('PRAGMA table_list').fetchall())"
docker compose exec api python -c "import sqlite3; db = sqlite3.connect('/data/email_assistant.db'); print(db.execute('SELECT email FROM users ORDER BY email').fetchall())"
```

**Uwaga:** `docker compose down -v` usuwa również volume `email_data` i wszystkie
zapisane w nim dane, w tym konta testowe. Użyj tego polecenia tylko wtedy, gdy
chcesz celowo wyczyścić bazę.

## Baza danych i API

Przy starcie API tworzy brakujące tabele. Wiadomości przechowują flagę `read`,
a zadania wskazują stan z tabeli `task_states`: `not started`, `started` lub
`finished`. Kategorie i priorytety również są słownikami powiązanymi przez ID.
Kategorie to `all`, `social`, `work`, `spam` i `trash`; priorytety to
`not-important`, `less-important`, `important`, `more-important` i
`very-important`.

Przy poprzedniej strukturze bazy automatyczna migracja nie jest wykonywana.
Do pracy z nowym schematem użyj nowej, pustej bazy. Przy Dockerze można utworzyć
ją przez usunięcie volume zgodnie z ostrzeżeniem powyżej.

API udostępnia `POST /auth/register`, `POST /auth/login` i `POST /auth/logout`.
Tokeny logowania wygasają po 12 godzinach; trasy poczty wymagają tokenu Bearer.
Hasło musi mieć co najmniej 8 znaków i jest przechowywane jako PBKDF2 hash z
losową solą.
