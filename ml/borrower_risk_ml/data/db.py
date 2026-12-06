"""SQLAlchemy engine for the source PostgreSQL database."""

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from borrower_risk_ml.config import DATABASE_URL


def get_engine(url: str = DATABASE_URL) -> Engine:
    return create_engine(url, pool_pre_ping=True)
