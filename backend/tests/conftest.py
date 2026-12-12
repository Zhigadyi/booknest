"""Тесты сервисов изолированы от ORM: вместо app.db.models подставляются простые классы.
Так правила предметной области проверяются без SQLAlchemy и БД; работа с БД проверяется в test_db_api.py."""

import importlib.util
import sys
import types
from datetime import UTC, datetime
from pathlib import Path

stub = types.ModuleType("app.db.models")


class _Entity:
    def __init__(self, **kwargs) -> None:
        self.__dict__.update(kwargs)


class Book(_Entity):
    genre_links: list
    on_hand = 0


class Loan(_Entity):
    returned_at = None  # как столбец без значения в БД


for name in ("Author", "User", "BookGenre", "Genre"):
    setattr(stub, name, type(name, (_Entity,), {}))
stub.Book = Book
stub.Loan = Loan
if "app.db.models" not in sys.modules:  # без настоящих моделей (их тянет SQLAlchemy) используем заглушку
    try:
        import sqlalchemy  # noqa: F401
    except ModuleNotFoundError:
        sys.modules["app.db.models"] = stub
    else:
        sys.modules["app.db.models"] = stub  # намеренно и тут: сервисные тесты не должны зависеть от ORM

T0 = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


# Нет настоящих PyJWT/passlib (среда без доступа к PyPI) — подключаем двойники из tests/shims; с настоящими пакетами они не нужны
SHIMS = str(Path(__file__).parent / "shims")
if importlib.util.find_spec("jwt") is None or importlib.util.find_spec("passlib") is None:
    sys.path.insert(0, SHIMS)
