"""Точка входа: только сборка приложения. Логика — в routers/, repositories/, schemas/, core/."""

from fastapi import FastAPI

from app.config import Settings, get_settings
from app.core.handlers import register_handlers
from app.core.logging import RequestLoggingMiddleware, configure_logging
from app.repositories.store import Store
from app.routers import authors, books, health

API_PREFIX = "/api/v1"
DESCRIPTION = """REST API каталога **BookNest**.

Ошибки: `404` — записи нет; `409` — конфликт (дубль ISBN, у автора есть книги);
`422` — нарушены ограничения полей или правила; `500` — внутренняя ошибка (подробности только в логе).
Тело ошибки: `{"detail": ...}`; для 422 `detail` — список `{loc, msg, type}`."""


def create_app(settings: Settings | None = None, store: Store | None = None) -> FastAPI:
    """Фабрика: тест передаёт свои настройки и чистое хранилище."""
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title=settings.app_name, version=settings.version, description=DESCRIPTION)
    app.state.store = store or Store(with_demo_data=settings.seed_demo_data)
    app.add_middleware(RequestLoggingMiddleware)
    register_handlers(app)
    app.include_router(health.router)
    app.include_router(books.router, prefix=API_PREFIX)
    app.include_router(authors.router, prefix=API_PREFIX)
    return app


app = create_app()
