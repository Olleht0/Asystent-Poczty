from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.database.connection import Base

class User(Base):
    """Reprezentuje konto użytkownika z unikatowym adresem e-mail i hasłem."""
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(Text, nullable=False)

class UserSession(Base):
    """Przechowuje skrót tokenu logowania, właściciela sesji i datę wygaśnięcia."""
    __tablename__ = "user_sessions"

    session_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

class TaskState(Base):
    """Definiuje słownik możliwych stanów zadania."""
    __tablename__ = "task_states"

    state_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

class Category(Base):
    """Definiuje słownik kategorii przypisywanych wiadomościom."""
    __tablename__ = "categories"

    category_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

class Priority(Base):
    """Definiuje słownik poziomów ważności używanych w analizie."""
    __tablename__ = "priorities"

    priority_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

class Email(Base):
    """Przechowuje wiadomość wraz z nadawcą, odbiorcą, datą i kategorią."""
    __tablename__ = "emails"

    email_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sender_id: Mapped[int] = mapped_column(
        "from", ForeignKey("users.user_id"), nullable=False
    )
    recipient_id: Mapped[int] = mapped_column(
        "to", ForeignKey("users.user_id"), nullable=False
    )
    subject: Mapped[str] = mapped_column(
        String(255), nullable=False, default=""
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    received_at: Mapped[date] = mapped_column(Date, nullable=False)
    read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.category_id"), nullable=True
    )

class Task(Base):
    """Reprezentuje zadanie użytkownika z terminem, statusem i weryfikacją."""
    __tablename__ = "tasks"

    task_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id"), nullable=False
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    state_id: Mapped[int] = mapped_column(
        ForeignKey("task_states.state_id"), nullable=False
    )
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

class Analysis(Base):
    """Zapisuje wynik analizy wiadomości, jej priorytet i podsumowanie."""
    __tablename__ = "analysis"

    analysis_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email_id: Mapped[int] = mapped_column(
        ForeignKey("emails.email_id"), nullable=False
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.category_id"), nullable=False
    )
    priority_id: Mapped[int] = mapped_column(
        ForeignKey("priorities.priority_id"), nullable=False
    )
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    suspicious_content: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)