import hashlib
import secrets
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.database_models import User, UserSession

PASSWORD_HASH_ITERATIONS = 600_000
PASSWORD_HASH_ALGORITHM = "pbkdf2_sha256"
ACCESS_TOKEN_TTL_HOURS = 12

DbSession = Annotated[Session, Depends(get_db)]
bearer_scheme = HTTPBearer(auto_error=False)

def hash_password(password: str) -> str:
    """Tworzy bezpieczny skrót hasła z losową solą za pomocą PBKDF2-HMAC.
    
    password: Hasło w postaci tekstowej.
    
    Zwraca: Tekst zawierający algorytm, liczbę iteracji, sól i skrót.
    """
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return (
        f"{PASSWORD_HASH_ALGORITHM}${PASSWORD_HASH_ITERATIONS}"
        f"${salt.hex()}${digest.hex()}"
    )

def verify_password(password: str, stored_hash: str) -> bool:
    """Sprawdza hasło na podstawie wcześniej zapisanego skrótu.
    
    password: Hasło podane podczas logowania.
    
    stored_hash: Zakodowane parametry i skrót hasła z bazy.
    
    Zwraca: True przy zgodności hasła; w przeciwnym razie False.
    """
    try:
        algorithm, iterations_text, salt_hex, digest_hex = stored_hash.split("$")
        if algorithm != PASSWORD_HASH_ALGORITHM:
            return False
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
    except (TypeError, ValueError):
        return False

    if (
        iterations != PASSWORD_HASH_ITERATIONS
        or len(salt) != 16
        or len(expected_digest) != 32
    ):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return secrets.compare_digest(actual_digest, expected_digest)

def hash_access_token(token: str) -> str:
    """Oblicza skrót SHA-256 tokenu służący do wyszukiwania sesji.
    
    token: Jawny token dostępu.
    
    Zwraca: Skrót tokenu zapisany szesnastkowo.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def utc_now_naive() -> datetime:
    """Pobiera aktualny czas UTC bez informacji o strefie czasowej.
    
    Zwraca: Obiekt datetime zgodny z datami przechowywanymi w bazie.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)

def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ],
    db: DbSession,
) -> User:
    """Weryfikuje token Bearer i wyszukuje przypisanego do niego użytkownika.
    
    credentials: Dane uwierzytelnienia odczytane z nagłówka HTTP.
    
    db: Sesja bazy danych.
    
    Zwraca: Obiekt User; nieprawidłowa lub wygasła sesja oznacza HTTP 401.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Wymagane jest zalogowanie",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_hash = hash_access_token(credentials.credentials)
    user_session = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == token_hash,
            UserSession.expires_at > utc_now_naive(),
        )
    )
    user = db.get(User, user_session.user_id) if user_session else None
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Sesja wygasła lub jest nieprawidłowa",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]