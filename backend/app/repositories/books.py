"""Репозиторий книг в памяти."""

from dataclasses import replace
from operator import attrgetter
from typing import Any

from app.core.errors import ConflictError, NotFoundError, UnprocessableError
from app.core.sorting import SortKey
from app.repositories.authors import AuthorRepository
from app.repositories.models import BookRecord

SORT_FIELDS = ("id", "title", "year", "pages", "created_at")


class BookRepository:
    def __init__(self, authors: AuthorRepository) -> None:
        self._authors = authors
        self._items: dict[int, BookRecord] = {}
        self._next_id = 1

    def list(
        self,
        q: str | None = None,
        genre: str | None = None,
        available_only: bool = False,
        author_id: int | None = None,
        sort: list[SortKey] | None = None,
    ) -> list[BookRecord]:
        items = list(self._items.values())
        if q:
            needle = q.casefold()
            names = {a.id: a.name.casefold() for a in self._authors.list(None, [])}
            items = [b for b in items if needle in b.title.casefold() or needle in names.get(b.author_id, "")]
        if genre:
            items = [b for b in items if b.genre == genre]
        if available_only:
            items = [b for b in items if b.copies_available > 0]
        if author_id is not None:
            items = [b for b in items if b.author_id == author_id]
        for key in reversed(sort or []):
            items.sort(key=attrgetter(key.field), reverse=key.descending)
        return [replace(b) for b in items]

    def has_books_of(self, author_id: int) -> bool:
        return any(b.author_id == author_id for b in self._items.values())

    def get(self, book_id: int) -> BookRecord:
        item = self._items.get(book_id)
        if item is None:
            raise NotFoundError("Книга не найдена")
        return replace(item)

    def _check_author(self, author_id: int) -> None:
        if not self._authors.exists(author_id):
            raise UnprocessableError("Автор с таким id не существует", ("body", "authorId"))

    def _check_isbn(self, isbn: str, own_id: int | None = None) -> None:
        if any(b.isbn == isbn and b.id != own_id for b in self._items.values()):
            raise ConflictError("Книга с таким ISBN уже существует")

    def create(self, data: dict[str, Any]) -> BookRecord:
        self._check_author(data["author_id"])
        self._check_isbn(data["isbn"])
        record = BookRecord(id=self._next_id, **data)
        self._items[record.id] = record
        self._next_id += 1
        return replace(record)

    def update(self, book_id: int, changes: dict[str, Any]) -> BookRecord:
        item = self._items.get(book_id)
        if item is None:
            raise NotFoundError("Книга не найдена")
        if "author_id" in changes:
            self._check_author(changes["author_id"])
        if "isbn" in changes:
            self._check_isbn(changes["isbn"], own_id=book_id)
        candidate = replace(item, **changes)  # собираем итог целиком и проверяем инвариант на нём
        if candidate.copies_available > candidate.copies_total:
            raise UnprocessableError("Доступных экземпляров не может быть больше, чем всего", ("body", "copiesAvailable"))
        self._items[book_id] = candidate
        return replace(candidate)

    def delete(self, book_id: int) -> None:
        if book_id not in self._items:
            raise NotFoundError("Книга не найдена")
        del self._items[book_id]
