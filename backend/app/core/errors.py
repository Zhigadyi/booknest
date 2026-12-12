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


class ErrorDetail(BaseModel):
    loc: list[str | int] = Field(examples=[["body", "isbn"]])
    msg: str
    type: str


class ErrorMessage(BaseModel):
    """Единое тело любой ошибки API."""

    code: str = Field(examples=["not_found"])
    message: str = Field(examples=["Книга не найдена"])
    details: list[ErrorDetail] = Field(default_factory=list)
    request_id: str = Field(examples=["3f2b8c1e9d7a4f60b5c2e18a9d04c7ab"])


# Описания возможных ответов для Swagger UI (подключаются в декораторах эндпоинтов)
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorMessage, "description": "Запись не найдена"}}
CONFLICT: dict[int | str, dict[str, Any]] = {409: {"model": ErrorMessage, "description": "Конфликт данных"}}

UNPROCESSABLE: dict[int | str, dict[str, Any]] = {422: {"model": ErrorMessage, "description": "Нарушены ограничения полей или правила"}}
UNAUTHORIZED: dict[int | str, dict[str, Any]] = {401: {"model": ErrorMessage, "description": "Нет токена или он недействителен"}}
FORBIDDEN: dict[int | str, dict[str, Any]] = {403: {"model": ErrorMessage, "description": "Недостаточно прав (нужна роль librarian)"}}
