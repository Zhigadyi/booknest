"""Разбор параметра sort: «-year,title» → [(year, по убыванию), (title, по возрастанию)]."""

from collections.abc import Collection
from dataclasses import dataclass

from app.core.errors import UnprocessableError


@dataclass(frozen=True)
class SortKey:
    field: str
    descending: bool


def parse_sort(value: str, allowed: Collection[str]) -> list[SortKey]:
    keys: list[SortKey] = []
    for raw in value.split(","):
        part = raw.strip()
        descending = part.startswith("-")
        field = part.removeprefix("-")
        if field not in allowed:
            options = ", ".join(sorted(allowed))
            raise UnprocessableError(f"Недопустимое поле сортировки «{field}». Допустимо: {options}", ("query", "sort"))
        if any(key.field == field for key in keys):
            raise UnprocessableError(f"Поле «{field}» указано в сортировке дважды", ("query", "sort"))
        keys.append(SortKey(field, descending))
    return keys
