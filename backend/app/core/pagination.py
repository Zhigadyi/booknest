"""Пагинация: чистая логика. Зависимость FastAPI (pagination_params) лежит в core/deps.py."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")

DEFAULT_SIZE = 20
MAX_SIZE = 100


@dataclass(frozen=True)
class Pagination:
    page: int = 1
    size: int = DEFAULT_SIZE

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


def paginate(items: Sequence[T], pagination: Pagination) -> tuple[list[T], int]:
    """Возвращает срез страницы и общее число элементов до среза."""
    start = pagination.offset
    return list(items[start : start + pagination.size]), len(items)
