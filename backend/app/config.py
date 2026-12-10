"""Настройки из переменных окружения (префикс BOOKNEST_) и файла .env. Пароль к БД в коде не хранится."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BOOKNEST_", env_file=".env", extra="ignore")

    app_name: str = "BookNest API"
    version: str = "0.8.0"
    log_level: str = "INFO"
    # DSN вида «драйвер://пользователь:пароль@хост:порт/база» — обязательная, значения по умолчанию нет
    database_url: str
    sql_echo: bool = False  # true — писать все SQL-запросы в лог (для проверки N+1)


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # database_url приходит из окружения
