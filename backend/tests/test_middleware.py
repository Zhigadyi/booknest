import asyncio
import logging

import pytest

from app.core.logging import RequestLoggingMiddleware


async def _call(app, path="/x"):
    sent = []

    async def receive():
        return {"type": "http.request", "body": b""}

    async def send(message):
        sent.append(message)

    await RequestLoggingMiddleware(app)({"type": "http", "method": "GET", "path": path}, receive, send)
    return sent


async def ok_app(scope, receive, send):
    await send({"type": "http.response.start", "status": 201, "headers": []})
    await send({"type": "http.response.body", "body": b"hi"})


async def crashing_app(scope, receive, send):
    raise RuntimeError("секрет")


def test_logs_status_and_adds_timing_header(caplog):
    caplog.set_level(logging.INFO, logger="booknest.access")
    sent = asyncio.run(_call(ok_app, "/api/v1/books"))
    headers = dict(sent[0]["headers"])
    assert float(headers[b"x-process-time-ms"]) >= 0
    assert "GET /api/v1/books -> 201" in caplog.text and " ms" in caplog.text


def test_logs_500_when_app_crashes_and_reraises(caplog):
    caplog.set_level(logging.INFO, logger="booknest.access")
    with pytest.raises(RuntimeError):
        asyncio.run(_call(crashing_app))
    assert "-> 500" in caplog.text


def test_non_http_scopes_pass_through():
    called = []

    async def app(scope, receive, send):
        called.append(scope["type"])

    asyncio.run(RequestLoggingMiddleware(app)({"type": "lifespan"}, None, None))
    assert called == ["lifespan"]
