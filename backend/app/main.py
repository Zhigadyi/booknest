"""Точка входа: только сборка приложения. Логика — в routers/ → services/ → repositories/."""

from fastapi import FastAPI
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings
from app.core.cors import configure_cors
from app.core.handlers import register_handlers
from app.core.logging import RequestLoggingMiddleware, configure_logging
from app.core.ratelimit import FailureLimiter
from app.db.session import make_engine, make_session_factory
from app.routers import auth, authors, books, health, loans, users

API_PREFIX = "/api/v1"
DESCRIPTION = """REST API каталога **BookNest** на PostgreSQL с JWT-аутентификацией.

Авторизация: кнопка **Authorize** (логин — e-mail). Роли: `member` — читает каталог, берёт и возвращает свои книги;
`librarian` — управляет каталогом и видит все выдачи.

Ошибки: `401` — нет/плохой токен или неверный логин; `403` — не хватает прав; `404` — записи нет (и чужая выдача);
`409` — конфликт; `422` — нарушены ограничения; `429` — слишком много попыток входа; `500` — внутренняя ошибка.
Тело любой ошибки: `{code, message, details, request_id}`; `details` — список `{loc, msg, type}` (для 422).
Тот же `request_id` приходит в заголовке `X-Request-ID` и записан в лог сервера."""


def create_app(settings: Settings | None = None, session_factory: sessionmaker[Session] | None = None) -> FastAPI:
    """Фабрика: тест передаёт свои настройки и фабрику сессий (другая БД). Схему создают миграции, не приложение."""
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title=settings.app_name, version=settings.version, description=DESCRIPTION)
    app.state.settings = settings
    app.state.limiter = FailureLimiter(settings.login_max_attempts, settings.login_window_seconds)
    app.state.ip_limiter = FailureLimiter(settings.login_max_attempts_per_ip, settings.login_window_seconds)
    app.state.session_factory = session_factory or make_session_factory(make_engine(settings.database_url, settings.sql_echo))
    app.add_middleware(RequestLoggingMiddleware)
    configure_cors(app, settings.cors_origins)  # добавлен последним — значит, внешний: заголовки CORS есть и у ответов с ошибкой
    register_handlers(app)
    app.include_router(health.router)
    for router in (auth.router, books.router, authors.router, users.router, loans.router):
        app.include_router(router, prefix=API_PREFIX)
    return app


def app_factory() -> FastAPI:
    """Для uvicorn: `uvicorn app.main:app_factory --factory` — приложение собирается при старте, а не при импорте."""
    return create_app()
