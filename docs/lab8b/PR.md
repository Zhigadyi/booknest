# ЛР 8, часть B: SQLAlchemy, Alembic, слои, выдача в транзакции

## Что сделано
- **Модели** `app/db/models.py` (SQLAlchemy 2.0, `Mapped[...]`) — все 7 таблиц части A, составной ключ `book_genres`, 1:1 `profiles`, имена ограничений и индексов совпадают со схемой. `copies_available` не хранится: считается подзапросом `on_hand` (`column_property`) вместе с выборкой книги.
- **Alembic**: ревизия `0001` (схема части A) и `0002` (два индекса из части A), у обеих есть `downgrade`. Строка подключения — из `BOOKNEST_DATABASE_URL` (pydantic-settings), в коде и `alembic.ini` её нет. `create_all()` нигде не вызывается (проверяет `test_contract.py`).
- **Слои** `routers → services → repositories`: SQL только в `repositories/`, правила (дубль ISBN, существование автора и жанра, нельзя уменьшить экземпляры ниже выданных, смена основного жанра, нельзя удалить автора с книгами и книгу с историей, правила выдачи) — в `services/`; роутеры сервисов не обходят. Контракт слоёв проверяют тесты исходников.
- **Сессия**: `get_db` — одна сессия на запрос из фабрики в `app.state`; `expire_on_commit=False`; engine и фабрика создаются в `create_app`, не на уровне модуля. Commit делает сервис (один на операцию, не в цикле).
- **Фильтрация, сортировка и пагинация — в БД**: `WHERE`/`ORDER BY …, id`/`LIMIT/OFFSET`, `count(*)` по тому же фильтру. Стабильный порядок: последний ключ сортировки всегда `id`.
- **N+1**: у списка книг `selectinload(author)` и `selectinload(genre_links).selectinload(genre)` — число запросов постоянно (count + книги + 3 подгрузки).
- **Выдача**: `POST /loans` — транзакция: `SELECT … FOR UPDATE` строки книги → проверка читателя/экземпляров → вставка → commit; 409 при отсутствии свободных экземпляров. Второй рубеж — частичный уникальный индекс «одна активная выдача на пару». Возврат — `PATCH /loans/{id}`.
- Новые ресурсы `/users`, `/loans`; изменения контракта описаны в `docs/api-design.md` (главное — `copiesAvailable` теперь вычисляется и не принимается во входных данных).

## Как проверить (с нуля)
```
cd backend && pip install -r requirements-dev.txt && cp .env.example .env   # впишите DSN
dropdb --if-exists booknest && createdb booknest
alembic upgrade head && psql -d booknest -f ../db/seed.sql
uvicorn app.main:app_factory --factory --reload
alembic downgrade -1 && alembic upgrade head       # откат и повтор
pytest && BOOKNEST_TEST_DATABASE_URL=... pytest tests/test_db_api.py
BOOKNEST_SQL_ECHO=true python scripts/sql_log_demo.py   # логи SQL: число запросов не растёт с размером страницы
```

## Конфликтный сценарий выдачи
`docs/lab8b/loan-conflict.txt` — два читателя берут последний экземпляр одновременно (`db/loan_race_demo.sh`, реальный PostgreSQL, те же SQL-шаги, что делает `LoanService.issue`):
- **без блокировки** оба получают книгу: на руках 2 при `copies_total = 1`;
- **с `FOR UPDATE`** второй ждёт и получает отказ (в API — 409): на руках 1.

## ⚠ Честно о проверке
Среда разработки без доступа к PyPI, поэтому **SQLAlchemy, Alembic, psycopg, FastAPI не были установлены и ни разу не запускались**. Код ORM-слоя, репозитории, `get_db`, роутеры и `env.py` написаны по документации SQLAlchemy 2.0 / Alembic, но не исполнялись. Что проверено реально и чем:
- **Настоящий PostgreSQL 16**: SQL миграций (`scripts/check_migrations_sql.py`: upgrade 0001→0002, схема совпала с `db/schema.sql + db/indexes.sql` по `pg_dump`, `downgrade -1` убирает индексы, `downgrade base` оставляет пустую базу, повторный upgrade работает); сверка моделей со схемой (`scripts/check_models_vs_db.py`, разбор `models.py` через ast: 7 таблиц, 34 столбца и их NULL, 29 имён ограничений/индексов, 6 ON DELETE совпали); гонка при выдаче (см. выше).
- **pytest, 61 тест**: правила сервисов на фейковых репозиториях (17), схемы Pydantic, пагинация/сортировка, middleware, контракт слоёв (SQL только в репозиториях, нет `create_all`, `expire_on_commit=False`, DSN не в коде, у миграций есть `downgrade`). `ruff check`, `ruff format --check`, `mypy --ignore-missing-imports`.
- **Не выполнялось**: `alembic upgrade head` как команда (проверен SQL миграций, не `env.py` и граф ревизий); 9 сквозных тестов `tests/test_db_api.py` (пропускаются без БД и библиотек), в том числе подсчёт запросов против N+1; **логи SQL «до и после» N+1 в этом PR отсутствуют** — их нужно снять `scripts/sql_log_demo.py` и приложить; `openapi.json` и скриншот Swagger; версии в `requirements.txt` установкой не проверялись.
- Вероятные места мелких правок после первого запуска: поведение `column_property` для только что созданной книги (после `flush` читаю её заново через `get`), порядок `UPDATE` при смене основного жанра (сначала снимаю старый флаг и делаю `flush`, чтобы не нарушить частичный уникальный индекс).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
