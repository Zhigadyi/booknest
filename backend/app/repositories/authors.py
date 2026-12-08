"""Репозиторий авторов в памяти. Интерфейс (методы) сохранится при переходе на БД в ЛР 8."""

from collections.abc import Callable
from dataclasses import replace
from typing import Any

from app.core.errors import ConflictError, NotFoundError
from app.core.sorting import SortKey
from app.repositories.models import AuthorRecord

SORT_FIELDS = ("id", "name", "birth_year")


def _by(field: str) -> Callable[[AuthorRecord], tuple[bool, Any]]:
    """Ключ сортировки: записи без значения (None) уходят в конец."""

    def key(record: AuthorRecord) -> tuple[bool, Any]:
        value = getattr(record, field)
        return (value is None, value if value is not None else 0)

    return key


class AuthorRepository:
    def __init__(self) -> None:
        self._items: dict[int, AuthorRecord] = {}
        self._next_id = 1
        self._has_books: Callable[[int], bool] = lambda _id: False  # подменяется Store: нельзя удалить автора с книгами

    def bind_books_check(self, check: Callable[[int], bool]) -> None:
        self._has_books = check

    def list(self, q: str | None, sort: list[SortKey]) -> list[AuthorRecord]:
        items = list(self._items.values())
        if q:
            needle = q.casefold()
            items = [a for a in items if needle in a.name.casefold()]
        for key in reversed(sort):  # устойчивая сортировка: от последнего ключа к первому
            items.sort(key=_by(key.field), reverse=key.descending)
        return [replace(a) for a in items]

    def get(self, author_id: int) -> AuthorRecord:
        item = self._items.get(author_id)
        if item is None:
            raise NotFoundError("Автор не найден")
        return replace(item)

    def exists(self, author_id: int) -> bool:
        return author_id in self._items

    def create(self, data: dict[str, Any]) -> AuthorRecord:
        record = AuthorRecord(id=self._next_id, **data)
        self._items[record.id] = record
        self._next_id += 1
        return replace(record)

    def update(self, author_id: int, changes: dict[str, Any]) -> AuthorRecord:
        item = self._items.get(author_id)
        if item is None:
            raise NotFoundError("Автор не найден")
        for name, value in changes.items():
            setattr(item, name, value)
        return replace(item)

    def delete(self, author_id: int) -> None:
        if author_id not in self._items:
            raise NotFoundError("Автор не найден")
        if self._has_books(author_id):
            raise ConflictError("Нельзя удалить автора, у которого есть книги")
        del self._items[author_id]
