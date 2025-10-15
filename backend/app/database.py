from __future__ import annotations

import os

# Optional: load variables from a local .env if present
try:  # keep optional so missing package won't break runtime
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Use env var if provided, otherwise default to your Docker Postgres on port 5433
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@127.0.0.1:5433/teblink",
)

# Create SQLAlchemy engine & session factory
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # auto-reconnect broken connections
    future=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)

def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
