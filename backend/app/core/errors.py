"""Доменные исключения: не зависят от FastAPI и не содержат текста исключений Python для клиента."""

from typing import Any

from pydantic import BaseModel, Field


class AppError(Exception):
    """Базовая ошибка приложения; status_code задаёт код HTTP-ответа."""

    status_code = 500

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class UnprocessableError(AppError):
    """Нарушение бизнес-правила, которое видно только при сверке с данными (не схемой)."""

    status_code = 422

    def __init__(self, message: str, loc: tuple[str | int, ...]) -> None:
        super().__init__(message)
        self.loc = loc


class ErrorMessage(BaseModel):
    """Тело ошибок 404 и 409."""

    detail: str = Field(examples=["Книга не найдена"])


# Описания возможных ответов для Swagger UI (подключаются в декораторах эндпоинтов)
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorMessage, "description": "Запись не найдена"}}
CONFLICT: dict[int | str, dict[str, Any]] = {409: {"model": ErrorMessage, "description": "Конфликт данных"}}

UNPROCESSABLE: dict[int | str, dict[str, Any]] = {422: {"description": "Нарушены ограничения полей или правила"}}
