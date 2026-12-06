"""Shared column helpers."""

from datetime import UTC, datetime

from app.extensions import db


def _utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)  # naive UTC


def created_at():
    return db.Column(db.DateTime, default=_utcnow, nullable=False)


def available_date():
    """Date the fact became known. Point-in-time joins must use available_date <= as_of_date."""
    return db.Column(db.Date, nullable=False, index=True)


def num(precision: int = 18, scale: int = 6):
    return db.Column(db.Numeric(precision, scale))
