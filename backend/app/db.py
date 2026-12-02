
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


# Create the database engine and manage the connection pool.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
)


# Create database sessions when requested.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
)


# Base class inherited by all SQLAlchemy models.
class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    """Provide one database session per request."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
