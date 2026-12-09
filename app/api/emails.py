from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.database.connection import get_db
from app.models.database_models import Category, Email, State, User
from app.models.schemas import EmailCreate, EmailRead
from app.security.authentication import get_current_user

router = APIRouter(
    prefix="/emails",
    tags=["Emails"],
    dependencies=[Depends(get_current_user)],
)

DbSession = Annotated[Session, Depends(get_db)]


def _email_select():
    """Buduje zapytanie pobierające wiadomości i adresy nadawców oraz odbiorców.
    
    Zwraca: Instrukcję SQLAlchemy z połączeniami do dwóch aliasów tabeli users.
    """
    sender = aliased(User)
    recipient = aliased(User)
    return (
        select(Email, sender.email, recipient.email)
        .join(sender, sender.user_id == Email.sender_id)
        .join(recipient, recipient.user_id == Email.recipient_id)
    )


def _email_response(
    email: Email, sender_email: str, recipient_email: str
) -> EmailRead:
    """Przekształca rekord wiadomości i adresy użytkowników w schemat API.
    
    email: Rekord wiadomości z bazy danych.
    
    sender_email: Adres e-mail nadawcy.
    
    recipient_email: Adres e-mail odbiorcy.
    
    Zwraca: Obiekt EmailRead gotowy do serializacji.
    """
    return EmailRead(
        email_id=email.email_id,
        sender_email=sender_email,
        recipient_email=recipient_email,
        body=email.body,
        received_at=email.received_at,
        state_id=email.state_id,
        category_id=email.category_id,
    )


@router.get("", response_model=list[EmailRead])
def get_emails(db: DbSession, user: Annotated[User, Depends(get_current_user)]):
    """Pobiera wiadomości otrzymane przez bieżącego użytkownika.
    
    db: Sesja bazy danych.
    
    user: Uwierzytelniony odbiorca wiadomości.
    
    Zwraca: Listę wiadomości uporządkowaną malejąco według identyfikatora.
    """
    statement = (
        _email_select()
        .where(Email.recipient_id == user.user_id)
        .order_by(Email.email_id.desc())
    )
    return [_email_response(*row) for row in db.execute(statement).all()]

@router.get("/{email_id}", response_model=EmailRead)
def get_email(
    email_id: int,
    db: DbSession,
    user: Annotated[User, Depends(get_current_user)],
):
    """Pobiera wskazaną wiadomość należącą do bieżącego odbiorcy.
    
    email_id: Identyfikator wyszukiwanej wiadomości.
    
    db: Sesja bazy danych.
    
    user: Uwierzytelniony odbiorca wiadomości.
    
    Zwraca: Dane wiadomości; brak uprawnień lub rekordu oznacza HTTP 404.
    """
    statement = _email_select().where(
        Email.email_id == email_id,
        Email.recipient_id == user.user_id,
    )
    row = db.execute(statement).one_or_none()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Wiadomość nie istnieje"
        )
    return _email_response(*row)

@router.post(
    "",
    response_model=EmailRead,
    status_code=201,
)
def create_email(
    email_data: EmailCreate,
    db: DbSession,
    user: Annotated[User, Depends(get_current_user)],
):
    """Zapisuje nową wiadomość od zalogowanego nadawcy.
    
    email_data: Treść, adres odbiorcy i opcjonalna kategoria.
    
    db: Sesja bazy danych.
    
    user: Zalogowany nadawca.
    
    Zwraca: Zapisany e-mail; brak odbiorcy lub kategorii oznacza HTTP 404.
    """
    recipient = db.scalar(
        select(User).where(User.email == email_data.recipient_email)
    )
    if recipient is None:
        raise HTTPException(status_code=404, detail="Odbiorca nie ma konta")

    state = db.scalar(select(State).where(State.name == "received"))
    if state is None:
        raise HTTPException(
            status_code=503,
            detail="Brak skonfigurowanego stanu poczty",
        )

    if (
        email_data.category_id is not None
        and db.get(Category, email_data.category_id) is None
    ):
        raise HTTPException(status_code=404, detail="Kategoria nie istnieje")

    email = Email(
        sender_id=user.user_id,
        recipient_id=recipient.user_id,
        body=email_data.body,
        received_at=date.today(),
        state_id=state.state_id,
        category_id=email_data.category_id,
    )

    db.add(email)
    db.commit()
    db.refresh(email)

    return _email_response(email, user.email, recipient.email)