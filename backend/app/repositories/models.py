"""Записи хранилища — обычные dataclass, не зависящие от FastAPI и Pydantic."""

from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class AuthorRecord:
    id: int
    name: str
    birth_year: int | None = None
    country: str | None = None
    bio: str = ""


@dataclass
class BookRecord:
    id: int
    title: str
    author_id: int
    isbn: str
    year: int
    genre: str
    pages: int
    copies_total: int
    copies_available: int
    description: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
