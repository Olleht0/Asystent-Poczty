import os
from pathlib import Path

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_FILE = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "email_assistant.db")))
DATABASE_URL = f"sqlite:///{DATABASE_FILE.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

class Base(DeclarativeBase):
    pass

CATEGORY_NAMES = ("all", "social", "work", "spam", "trash")
STATE_NAMES = ("received",)
PRIORITY_NAMES = (
    "not-important",
    "less-important",
    "important",
    "more-important",
    "very-important",
)

def seed_lookup_tables(db: Session) -> None:
    from app.models.database_models import Category, Priority, State

    db.execute(
        insert(Category)
        .values([{"name": name} for name in CATEGORY_NAMES])
        .on_conflict_do_nothing(index_elements=["name"])
    )
    db.execute(
        insert(State)
        .values([{"name": name} for name in STATE_NAMES])
        .on_conflict_do_nothing(index_elements=["name"])
    )
    db.execute(
        insert(Priority)
        .values([{"name": name} for name in PRIORITY_NAMES])
        .on_conflict_do_nothing(index_elements=["name"])
    )

def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        analysis_columns = {
            column["name"] for column in inspect(connection).get_columns("analysis")
        }
        if "summary" not in analysis_columns:
            connection.execute(text("ALTER TABLE analysis ADD COLUMN summary TEXT"))

    with SessionLocal.begin() as db:
        seed_lookup_tables(db)

def get_db():
    with SessionLocal() as db:
        yield db