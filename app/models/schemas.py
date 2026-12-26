import re
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

class EmailCreate(BaseModel):
    """Waliduje dane przekazywane podczas tworzenia wiadomości."""
    recipient_email: str = Field(min_length=3, max_length=255)
    subject: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1, max_length=20000)
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("subject")
    @classmethod
    def validate_subject(cls, value: str) -> str:
        """Usuwa spacje wokół tematu i odrzuca pusty temat."""
        normalized = value.strip()
        if not normalized:
            raise ValueError("Podaj temat wiadomości")
        return normalized

    @field_validator("recipient_email")
    @classmethod
    def normalize_recipient_email(cls, value: str) -> str:
        """
        Usuwa zbędne spacje i normalizuje adres odbiorcy do małych liter.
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
    subject: str
    body: str
    received_at: date
    read: bool
    category_id: int | None


class AuthCredentials(BaseModel):
    """Waliduje adres e-mail i hasło używane do rejestracji lub logowania."""
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """
        Normalizuje adres logowania i sprawdza jego podstawowy format.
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