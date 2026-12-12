"""Правила проверки настроек — чистые функции (тестируются без pydantic-settings)."""


def check_origins(origins: list[str]) -> list[str]:
    for origin in origins:
        if "*" in origin or not origin.startswith(("http://", "https://")) or origin.endswith("/"):
            raise ValueError(f"CORS-источник должен быть явным (схема://хост[:порт], без «*» и «/» в конце): {origin!r}")
    return origins


def check_secret(value: str) -> str:
    if value.lower().startswith(("change", "secret", "your", "example")) or len(set(value)) < 8:
        raise ValueError("SECRET_KEY похож на заглушку: сгенерируйте случайный (openssl rand -hex 32)")
    return value
