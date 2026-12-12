"""Единые обработчики ошибок. Любой ответ с ошибкой — {code, message, details, request_id}; текст и трассировка
исключений Python наружу не уходят (подробности — только в лог, по request_id)."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.error_body import error_body, validation_details
from app.core.errors import AppError, TooManyRequestsError, UnauthorizedError, UnprocessableError
from app.core.request_context import REQUEST_ID_HEADER, get_request_id

log = logging.getLogger("booknest")


def _respond(status: int, message: str, details: list | None = None, headers: dict[str, str] | None = None) -> JSONResponse:
    rid = get_request_id()
    content = error_body(status, message, rid, details)
    return JSONResponse(status_code=status, content=content, headers={**(headers or {}), REQUEST_ID_HEADER: rid})


async def handle_app_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    if isinstance(exc, UnprocessableError):  # тот же вид details, что у ошибок схем Pydantic
        return _respond(422, exc.message, [{"loc": list(exc.loc), "msg": exc.message, "type": "business_rule"}])
    headers: dict[str, str] = {}
    if isinstance(exc, UnauthorizedError):
        headers["WWW-Authenticate"] = "Bearer"
    if isinstance(exc, TooManyRequestsError):
        headers["Retry-After"] = str(exc.retry_after)
    return _respond(exc.status_code, exc.message, headers=headers)


async def handle_validation(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    return _respond(422, "Данные не прошли проверку", validation_details(list(exc.errors())))


async def handle_http(_: Request, exc: Exception) -> JSONResponse:
    """404 несуществующего маршрута, 405 и прочие HTTPException фреймворка."""
    assert isinstance(exc, StarletteHTTPException)
    message = "Не найдено" if exc.status_code == 404 else "Метод не поддерживается" if exc.status_code == 405 else "Запрос отклонён"
    return _respond(exc.status_code, message, headers=dict(exc.headers or {}))


async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
    log.exception("Необработанная ошибка: %s %s", request.method, request.url.path)  # трассировка — только в лог
    return _respond(500, "Внутренняя ошибка сервера")


def register_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(RequestValidationError, handle_validation)
    app.add_exception_handler(StarletteHTTPException, handle_http)
    app.add_exception_handler(Exception, handle_unexpected)
