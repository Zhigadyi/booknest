"""Middleware запроса: присваивает request_id (заголовок X-Request-ID в ответе), пишет метод, путь, статус и время.
Чистый ASGI — без обёрток вокруг тела ответа."""

import logging
import time

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.request_context import REQUEST_ID_HEADER, get_request_id, new_request_id, set_request_id

log = logging.getLogger("booknest.access")


class RequestIdFilter(logging.Filter):
    """Добавляет request_id в каждую запись лога (в том числе из обработчиков ошибок и SQL)."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = get_request_id()
        return True


class RequestLoggingMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        rid = new_request_id(Headers(scope=scope).get(REQUEST_ID_HEADER))
        set_request_id(rid)
        started = time.perf_counter()
        status = 500  # если приложение упало до ответа, залогируем 500

        async def send_wrapper(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                elapsed_ms = (time.perf_counter() - started) * 1000
                headers = message.setdefault("headers", [])
                headers.append((b"x-process-time-ms", f"{elapsed_ms:.2f}".encode()))
                if not any(name.lower() == b"x-request-id" for name, _ in headers):  # обработчики ошибок уже могли добавить
                    headers.append((b"x-request-id", rid.encode()))
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
            log.info("%s %s -> %s %.1f ms", scope["method"], scope["path"], status, elapsed_ms)


def configure_logging(level: str) -> None:
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s [%(request_id)s] %(name)s: %(message)s")
    for handler in logging.getLogger().handlers:
        if not any(isinstance(f, RequestIdFilter) for f in handler.filters):
            handler.addFilter(RequestIdFilter())
