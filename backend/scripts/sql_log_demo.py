"""Логи SQL для проверки N+1: выполняет список книг и считает запросы. Нужны установленные зависимости и применённые миграции.
Использование: BOOKNEST_DATABASE_URL=... BOOKNEST_SQL_ECHO=true python scripts/sql_log_demo.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import event  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db.session import make_engine, make_session_factory  # noqa: E402
from app.repositories.books import BookRepository  # noqa: E402


def main() -> None:
    engine = make_engine(get_settings().database_url, echo=True)
    counter: list[str] = []
    event.listen(engine, "before_cursor_execute", lambda *args: counter.append(args[2]))
    with make_session_factory(engine)() as session:
        books, total = BookRepository(session).list(None, None, False, None, [], 0, 30)
        rows = [(b.title, b.author.name, b.genre, b.genres, b.copies_available) for b in books]  # обращаемся ко всем связям
    print(f"\nКниг: {len(rows)} из {total}. SQL-запросов: {len(counter)} (без N+1 число не зависит от размера страницы)")


if __name__ == "__main__":
    main()
