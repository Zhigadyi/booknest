"""Точка входа: только сборка приложения. Логика — в routers/ → services/ → repositories/."""

from fastapi import FastAPI
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings
from app.core.handlers import register_handlers
from app.core.logging import RequestLoggingMiddleware, configure_logging
from app.db.session import make_engine, make_session_factory
from app.routers import authors, books, health, loans, users

API_PREFIX = "/api/v1"
DESCRIPTION = """REST API каталога **BookNest** на PostgreSQL.

Ошибки: `404` — записи нет; `409` — конфликт (дубль ISBN/e-mail, нет свободных экземпляров, у автора есть книги);
`422` — нарушены ограничения полей или правила; `500` — внутренняя ошибка (подробности только в логе).
Тело ошибки: `{"detail": ...}`; для 422 `detail` — список `{loc, msg, type}`."""


def create_app(settings: Settings | None = None, session_factory: sessionmaker[Session] | None = None) -> FastAPI:
    """Фабрика: тест передаёт свои настройки и фабрику сессий (другая БД). Схему создают миграции, не приложение."""
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title=settings.app_name, version=settings.version, description=DESCRIPTION)
    app.state.session_factory = session_factory or make_session_factory(make_engine(settings.database_url, settings.sql_echo))
    app.add_middleware(RequestLoggingMiddleware)
    register_handlers(app)
    app.include_router(health.router)
    for router in (books.router, authors.router, users.router, loans.router):
        app.include_router(router, prefix=API_PREFIX)
    return app


def app_factory() -> FastAPI:
    """Для uvicorn: `uvicorn app.main:app_factory --factory` — приложение собирается при старте, а не при импорте."""
    return create_app()
