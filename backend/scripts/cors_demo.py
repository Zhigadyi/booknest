"""Демонстрация CORS на настоящем CORSMiddleware (Starlette): ошибочная настройка и наша. Запуск: python scripts/cors_demo.py"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from starlette.applications import Starlette  # noqa: E402
from starlette.middleware.cors import CORSMiddleware  # noqa: E402
from starlette.requests import Request  # noqa: E402
from starlette.responses import PlainTextResponse  # noqa: E402
from starlette.routing import Route  # noqa: E402
from starlette.types import ASGIApp, Message  # noqa: E402

from app.core.cors import configure_cors  # noqa: E402


async def ok(_request: Request) -> PlainTextResponse:
    return PlainTextResponse("данные пользователя")


async def call(app: ASGIApp, method: str, headers: dict[str, str]) -> tuple[int, dict[str, str]]:
    sent: list[Message] = []

    async def receive() -> Message:
        return {"type": "http.request", "body": b""}

    async def send(message: Message) -> None:
        sent.append(message)

    scope = {
        "type": "http",
        "method": method,
        "path": "/me",
        "query_string": b"",
        "scheme": "http",
        "server": ("t", 80),
        "client": ("c", 1),
        "root_path": "",
        "http_version": "1.1",
        "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
    }
    await app(scope, receive, send)
    start = next(m for m in sent if m["type"] == "http.response.start")
    return start["status"], {k.decode(): v.decode() for k, v in start["headers"] if k.decode().startswith("access-control")}


def build(good: bool) -> Starlette:
    app = Starlette(routes=[Route("/me", ok)])
    if good:
        configure_cors(app, ["http://localhost:5173"])
    else:  # ТАК НЕЛЬЗЯ: любой сайт читает ответы от имени пользователя
        app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    return app


async def main() -> None:
    for title, good in (
        ("ОШИБОЧНО: allow_origins=['*'] + allow_credentials=True", False),
        ("НАША настройка: явный список, credentials выключены", True),
    ):
        print(f"\n=== {title}")
        app = build(good)
        for origin in ("http://evil.example", "http://localhost:5173"):
            status, headers = await call(app, "GET", {"Origin": origin, "Cookie": "session=1"})
            print(f"  GET /me, Origin={origin:<24} → {status}, {headers or 'заголовков CORS нет (браузер заблокирует чтение ответа)'}")
            status, headers = await call(
                app,
                "OPTIONS",
                {"Origin": origin, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "authorization"},
            )
            print(f"  preflight POST, Origin={origin:<18} → {status}, {headers or 'нет заголовков'}")


asyncio.run(main())
