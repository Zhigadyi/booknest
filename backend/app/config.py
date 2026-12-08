"""Настройки приложения: значения по умолчанию + переопределение переменными окружения BOOKNEST_*."""

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    app_name: str = "BookNest API"
    version: str = "0.7.0"
    log_level: str = "INFO"
    seed_demo_data: bool = True  # демонстрационные данные для Swagger UI; в тестах выключаются


@lru_cache
def get_settings() -> Settings:
    defaults = Settings()
    return Settings(
        log_level=os.environ.get("BOOKNEST_LOG_LEVEL", defaults.log_level),
        seed_demo_data=os.environ.get("BOOKNEST_SEED", "1") != "0",
    )
