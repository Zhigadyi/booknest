"""Матрица прав: операция → какие роли допущены. Единый источник правды и для зависимостей FastAPI, и для таблицы в PR."""

from typing import Literal

Role = Literal["member", "librarian"]
LIBRARIAN: Role = "librarian"
MEMBER: Role = "member"

# Гость (без токена) здесь не значится: любая защищённая операция даёт ему 401
PERMISSIONS: dict[str, frozenset[Role]] = {
    "catalog:write": frozenset({LIBRARIAN}),  # POST/PATCH/DELETE книг и авторов
    "users:list": frozenset({LIBRARIAN}),
    "loans:issue": frozenset({MEMBER, LIBRARIAN}),  # member — только себе
    "loans:read": frozenset({MEMBER, LIBRARIAN}),  # member — только свои (чужие 404), librarian — все
    "loans:return": frozenset({MEMBER, LIBRARIAN}),
}


def is_allowed(role: str, action: str) -> bool:
    return role in PERMISSIONS.get(action, frozenset())
