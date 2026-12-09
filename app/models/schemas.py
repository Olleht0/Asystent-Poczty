import re
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

class EmailCreate(BaseModel):
    recipient_email: str = Field(min_length=3, max_length=255)
    body: str = Field(min_length=1, max_length=20000)
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("recipient_email")
    @classmethod
    def normalize_recipient_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Podaj prawidłowy adres e-mail odbiorcy")
        return normalized


class EmailRead(BaseModel):
    email_id: int
    sender_email: str
    recipient_email: str
    body: str
    received_at: date
    state_id: int
    category_id: int | None


class AuthCredentials(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValueError("Podaj prawidłowy adres e-mail")
        return normalized

class AuthUserRead(BaseModel):
    user_id: int
    email: str

    model_config = ConfigDict(from_attributes=True)

class AuthResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_at: datetime
    user: AuthUserRead