import secrets
from datetime import timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.database_models import User, UserSession
from app.models.schemas import AuthCredentials, AuthResponse, AuthUserRead
from app.security.authentication import (
    ACCESS_TOKEN_TTL_HOURS,
    CurrentUser,
    bearer_scheme,
    hash_access_token,
    hash_password,
    utc_now_naive,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

DbSession = Annotated[Session, Depends(get_db)]

def issue_session(db: Session, user: User) -> AuthResponse:
    """Tworzy sesję uwierzytelnienia dla wskazanego użytkownika.
    
    db: Sesja bazy danych, w której zapisywany jest skrót tokenu.
    
    user: Użytkownik, dla którego ma zostać wystawiony token.
    
    Zwraca: Dane tokenu, datę wygaśnięcia oraz dane użytkownika.
    """
    token = secrets.token_urlsafe(32)
    expires_at = utc_now_naive() + timedelta(hours=ACCESS_TOKEN_TTL_HOURS)
    db.add(
        UserSession(
            user_id=user.user_id,
            token_hash=hash_access_token(token),
            expires_at=expires_at,
        )
    )
    db.commit()
    return AuthResponse(
        access_token=token,
        expires_at=expires_at.replace(tzinfo=timezone.utc),
        user=AuthUserRead.model_validate(user),
    )

@router.post("/register", response_model=AuthResponse, status_code=201)
def register(payload: AuthCredentials, db: DbSession):
    """Rejestruje nowe konto i od razu tworzy sesję użytkownika.
    
    payload: Zweryfikowany adres e-mail i hasło.
    
    db: Sesja bazy danych.
    
    Zwraca: Dane nowej sesji; przy zajętym adresie zgłasza HTTP 409.
    """
    user = User(email=payload.email, password=hash_password(payload.password))
    db.add(user)
    try:
        db.flush()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Konto z tym adresem e-mail już istnieje",
        ) from error
    return issue_session(db, user)

@router.post("/login", response_model=AuthResponse)
def login(payload: AuthCredentials, db: DbSession):
    """Weryfikuje dane logowania i wystawia nową sesję.
    
    payload: Dane logowania przekazane przez klienta.
    
    db: Sesja bazy danych.
    
    Zwraca: Dane sesji; przy nieprawidłowych danych zgłasza HTTP 401.
    """
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password):
        raise HTTPException(
            status_code=401,
            detail="Nieprawidłowy adres e-mail lub hasło",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return issue_session(db, user)

@router.get("/me", response_model=AuthUserRead)
def get_authenticated_user(user: CurrentUser):
    """Udostępnia dane aktualnie uwierzytelnionego użytkownika.
    
    user: Użytkownik ustalony przez zależność uwierzytelniającą.
    
    Zwraca: Dane użytkownika zgodne ze schematem odpowiedzi.
    """
    return user

@router.post("/logout")
def logout(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ],
    user: CurrentUser,
    db: DbSession,
):
    """Unieważnia bieżącą sesję na podstawie tokenu Bearer.
    
    credentials: Dane nagłówka Authorization.
    
    user: Aktualnie zalogowany użytkownik.
    
    db: Sesja bazy danych.
    
    Zwraca: Potwierdzenie wylogowania; brak tokenu oznacza HTTP 401.
    """
    if credentials is None:
        raise HTTPException(status_code=401, detail="Brak tokenu sesji")

    user_session = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == hash_access_token(credentials.credentials),
            UserSession.user_id == user.user_id,
        )
    )
    if user_session is not None:
        db.delete(user_session)
        db.commit()
    return {"message": "Wylogowano"}