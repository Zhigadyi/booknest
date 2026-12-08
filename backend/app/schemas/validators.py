"""Пользовательские валидаторы Pydantic (используются через AfterValidator в Annotated-типах)."""

import re
from datetime import UTC, datetime

_ISBN_SEPARATORS = re.compile(r"[-\s]")


def validate_isbn13(value: str) -> str:
    """ISBN-13: 13 цифр (дефисы и пробелы допустимы) и верная контрольная цифра. Возвращает только цифры."""
    digits = _ISBN_SEPARATORS.sub("", value)
    if not re.fullmatch(r"\d{13}", digits):
        raise ValueError("ISBN-13 состоит ровно из 13 цифр, дефисы допустимы")
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(digits[:12]))
    if (10 - total % 10) % 10 != int(digits[12]):
        raise ValueError("Неверный ISBN: не сходится контрольная цифра")
    return digits


def validate_not_future_year(value: int) -> int:
    if value > datetime.now(UTC).year:
        raise ValueError("Год издания не может быть в будущем")
    return value


def validate_person_name(value: str) -> str:
    """Имя автора: без цифр и управляющих символов, минимум два символа."""
    if len(value) < 2:
        raise ValueError("Имя — минимум 2 символа")
    if any(ch.isdigit() or not ch.isprintable() for ch in value):
        raise ValueError("Имя не может содержать цифры и служебные символы")
    return value
