
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings


# Creates the SQLAlchemy engine and manages the connection pool.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
)

# Creates database sessions when requested.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


# Base class for all SQLAlchemy models.
class Base(DeclarativeBase):
    pass


# Provides one database session per API request.
def get_db() -> Generator:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
