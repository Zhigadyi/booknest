"""Единые обработчики ошибок. Клиент получает {"detail": ...}; текст исключений Python наружу не уходит."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.errors import AppError, TooManyRequestsError, UnauthorizedError, UnprocessableError

log = logging.getLogger("booknest")


async def handle_app_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    if isinstance(exc, UnprocessableError):  # тот же формат, что у ошибок схем Pydantic
        detail = [{"loc": list(exc.loc), "msg": exc.message, "type": "business_rule"}]
        return JSONResponse(status_code=422, content={"detail": detail})
    headers: dict[str, str] = {}
    if isinstance(exc, UnauthorizedError):
        headers["WWW-Authenticate"] = "Bearer"
    if isinstance(exc, TooManyRequestsError):
        headers["Retry-After"] = str(exc.retry_after)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message}, headers=headers)


async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
    log.exception("Необработанная ошибка: %s %s", request.method, request.url.path)  # подробности — только в лог
    return JSONResponse(status_code=500, content={"detail": "Внутренняя ошибка сервера"})


def register_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(Exception, handle_unexpected)
