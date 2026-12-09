import re
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

class EmailCreate(BaseModel):
    """Waliduje dane przekazywane podczas tworzenia wiadomości."""
    recipient_email: str = Field(min_length=3, max_length=255)
    body: str = Field(min_length=1, max_length=20000)
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("recipient_email")
    @classmethod
    def normalize_recipient_email(cls, value: str) -> str:
        """Usuwa zbędne spacje i normalizuje adres odbiorcy do małych liter.
        
        cls: Klasa schematu Pydantic.
        
        value: Adres e-mail przekazany w żądaniu.
        
        Zwraca: Znormalizowany adres; niepoprawny format zgłasza ValueError.
        """
        normalized = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Podaj prawidłowy adres e-mail odbiorcy")
        return normalized


class EmailRead(BaseModel):
    """Określa strukturę wiadomości zwracanej przez API."""
    email_id: int
    sender_email: str
    recipient_email: str
    body: str
    received_at: date
    state_id: int
    category_id: int | None


class AuthCredentials(BaseModel):
    """Waliduje adres e-mail i hasło używane do rejestracji lub logowania."""
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Normalizuje adres logowania i sprawdza jego podstawowy format.
        
        cls: Klasa schematu Pydantic.
        
        value: Adres e-mail otrzymany od użytkownika.
        
        Zwraca: Adres zapisany małymi literami; niepoprawny format zgłasza ValueError.
        """
        normalized = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Podaj prawidłowy adres e-mail")
        return normalized

class AuthUserRead(BaseModel):
    """Określa publiczne dane użytkownika zwracane w odpowiedzi API."""
    user_id: int
    email: str

    model_config = ConfigDict(from_attributes=True)

class AuthResponse(BaseModel):
    """Określa odpowiedź z tokenem sesji, terminem ważności i użytkownikiem."""
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_at: datetime
    user: AuthUserRead

class ClassificationRead(BaseModel):
    """Waliduje kategorię, priorytet i ocenę bezpieczeństwa modelu."""
    model_config = ConfigDict(extra="forbid")
    category: Literal["social", "work", "spam"]
    priority: Literal[
        "not-important", "less-important", "important",
        "more-important", "very-important",
    ]
    confidence: float = Field(ge=0, le=1)
    suspicious_content: bool


class SummaryRead(BaseModel):
    """Waliduje streszczenie wiadomości."""
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(min_length=1, max_length=4000)


class TaskSuggestion(BaseModel):
    """Opisuje proponowane zadanie, jeszcze nie zapisane w bazie."""
    model_config = ConfigDict(extra="forbid")
    body: str = Field(min_length=1, max_length=2000)
    due_date: date | None


class TaskExtractionRead(BaseModel):
    """Waliduje listę zadań wyodrębnionych przez model."""
    model_config = ConfigDict(extra="forbid")
    tasks: list[TaskSuggestion] = Field(max_length=30)


class ReplyRead(BaseModel):
    """Przechowuje propozycję odpowiedzi, bez jej wysyłania."""
    model_config = ConfigDict(extra="forbid")
    reply: str = Field(min_length=1, max_length=10000)


class AnalysisRead(ClassificationRead):
    """Zwraca wynik analizy i propozycje zadań dla wiadomości."""
    email_id: int
    summary: str
    tasks: list[TaskSuggestion]
