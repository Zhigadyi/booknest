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


class UnauthorizedError(AppError):
    """Нет или недействителен токен / неверные учётные данные."""

    status_code = 401


class ForbiddenError(AppError):
    """Пользователь известен, но прав на операцию у него нет."""

    status_code = 403


class TooManyRequestsError(AppError):
    status_code = 429

    def __init__(self, message: str, retry_after: int) -> None:
        super().__init__(message)
        self.retry_after = retry_after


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
UNAUTHORIZED: dict[int | str, dict[str, Any]] = {401: {"model": ErrorMessage, "description": "Нет токена или он недействителен"}}
FORBIDDEN: dict[int | str, dict[str, Any]] = {403: {"model": ErrorMessage, "description": "Недостаточно прав (нужна роль librarian)"}}
