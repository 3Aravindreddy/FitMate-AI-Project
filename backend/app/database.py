"""SQLAlchemy database engine and session management."""

from typing import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import get_settings


class Base(DeclarativeBase):
    """Declarative base class for ORM models."""


settings = get_settings()
# SQLite needs this local-development option; PostgreSQL must not receive it.
connect_args = {"check_same_thread": False} if settings.is_sqlite else {}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    pool_pre_ping=not settings.is_sqlite,
    future=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables if they do not exist."""
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _apply_lightweight_migrations()


def _apply_lightweight_migrations() -> None:
    """Add small backwards-compatible columns for existing SQLite or PostgreSQL tables."""
    inspector = inspect(engine)
    if "user_profile" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("user_profile")}
    if "user_type" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE user_profile ADD COLUMN user_type VARCHAR(20) NOT NULL DEFAULT 'student'")
            )
