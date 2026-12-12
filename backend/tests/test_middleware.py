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

    await RequestLoggingMiddleware(app)({"type": "http", "method": "GET", "path": path, "headers": []}, receive, send)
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


# ---- ЛР 10: request_id и единый формат ошибки ----
def test_request_id_generated_and_returned_in_header(caplog):
    from app.core.logging import RequestIdFilter

    caplog.set_level(logging.INFO, logger="booknest.access")
    caplog.handler.addFilter(RequestIdFilter())
    sent = asyncio.run(_call(ok_app))
    rid = dict(sent[0]["headers"])[b"x-request-id"].decode()
    assert len(rid) == 32
    assert rid in caplog.handler.format(caplog.records[-1]) or caplog.records[-1].request_id == rid


def test_safe_incoming_request_id_is_kept_and_unsafe_replaced():
    from app.core.request_context import new_request_id

    assert new_request_id("abc-12345678") == "abc-12345678"
    for bad in ("short", "x" * 80, "evil\nid-12345678", "a b c d e f g h", None, ""):
        out = new_request_id(bad)
        assert out != bad and len(out) == 32


def test_error_body_has_four_fields_and_list_details():
    from app.core.error_body import error_body, validation_details

    body = error_body(409, "Дубликат", "rid1")
    assert body == {"code": "conflict", "message": "Дубликат", "details": [], "request_id": "rid1"}
    assert error_body(500, "x", "r")["code"] == "internal_error"
    raw = [{"loc": ("body", "pw"), "msg": "short", "type": "string_too_short", "input": "секретный-пароль", "ctx": {"min": 8}}]
    assert validation_details(raw) == [{"loc": ["body", "pw"], "msg": "short", "type": "string_too_short"}]
