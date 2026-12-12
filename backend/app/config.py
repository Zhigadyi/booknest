"""Настройки из переменных окружения (префикс BOOKNEST_) и файла .env. Секреты в коде не хранятся и значений по умолчанию не имеют."""

from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.settings_rules import check_origins, check_secret


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BOOKNEST_", env_file=".env", extra="ignore")

    app_name: str = "BookNest API"
    version: str = "0.10.0"
    log_level: str = "INFO"
    # DSN вида «драйвер://пользователь:пароль@хост:порт/база» — обязательная, значения по умолчанию нет
    database_url: str
    sql_echo: bool = False  # true — писать все SQL-запросы в лог (для проверки N+1)

    # Ключ подписи JWT: обязателен, по умолчанию нет; не короче 32 символов (`openssl rand -hex 32`)
    secret_key: Annotated[str, Field(min_length=32)]
    access_token_minutes: Annotated[int, Field(ge=15, le=30)] = 15
    refresh_token_days: Annotated[int, Field(ge=1, le=7)] = 7
    # Явный список источников для CORS, JSON-массивом: ["http://localhost:5173"]. По умолчанию — ни один.
    cors_origins: list[str] = []
    login_max_attempts: int = 5  # неудачных входов на пару IP + e-mail за окно
    login_max_attempts_per_ip: int = 20  # неудачных входов с одного IP за окно (перебор разных аккаунтов)
    login_window_seconds: int = 300

    @field_validator("cors_origins")
    @classmethod
    def origins_are_explicit(cls, value: list[str]) -> list[str]:
        return check_origins(value)

    @field_validator("secret_key")
    @classmethod
    def secret_is_not_a_placeholder(cls, value: str) -> str:
        return check_secret(value)


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # database_url и secret_key приходят из окружения
