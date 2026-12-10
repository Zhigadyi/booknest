# BookNest API (ЛР 7–8)

REST API каталога на FastAPI + SQLAlchemy 2.0 + PostgreSQL. Слои: `routers → services → repositories`;
правила предметной области — в `services/`, SQL — только в `repositories/`.

## Запуск с нуля
```
cd backend
python -m venv .venv && source .venv/bin/activate            # Python 3.12+
pip install -r requirements-dev.txt
cp .env.example .env                                           # впишите свою строку подключения (файл не коммитится)
createdb booknest                                              # или: dropdb --if-exists booknest && createdb booknest
alembic upgrade head                                           # схема создаётся только миграциями
psql -d booknest -f ../db/seed.sql                             # демо-данные (5 авторов, 30 книг, 10 читателей, 20 выдач)
uvicorn app.main:app_factory --factory --reload --port 8000    # http://localhost:8000/docs
```
Откат: `alembic downgrade -1` (убирает индексы ревизии 0002), `alembic downgrade base` (удаляет таблицы).

## Проверки
```
pytest                                    # сервисы (фейки), схемы, ядро, контракт слоёв, middleware
BOOKNEST_TEST_DATABASE_URL=postgresql+psycopg://...  pytest tests/test_db_api.py   # сквозные тесты на PostgreSQL (СТИРАЮТ данные базы!)
ruff check . && ruff format --check . && mypy app
python scripts/export_openapi.py          # backend/openapi.json
python scripts/check_migrations_sql.py    # SQL миграций на живой PostgreSQL без alembic (psql в PATH)
python scripts/check_models_vs_db.py DB   # сверка моделей со схемой БД
BOOKNEST_SQL_ECHO=true python scripts/sql_log_demo.py   # логи SQL и число запросов (N+1)
```

## Настройки (BOOKNEST_*, см. `.env.example`)
`DATABASE_URL` (обязательно), `LOG_LEVEL`, `SQL_ECHO`.

## Эндпоинты (префикс `/api/v1`, кроме `/health`)
| Метод и путь | Успех | Ошибки |
|---|---|---|
| `GET /health` | 200 | — |
| `GET /books?q&genre&available_only&sort&page&size` | 200 `{items,total,page,size}` | 422 |
| `POST /books` | 201 | 409 ISBN, 422 |
| `GET/PATCH /books/{id}` | 200 | 404, (PATCH) 409, 422 |
| `DELETE /books/{id}` | 204 | 404, 409 если есть история выдач |
| `GET/POST /authors`, `GET/PATCH/DELETE /authors/{id}`, `GET /authors/{id}/books` | 200/201/204 | 404, 409, 422 |
| `GET/POST /users`, `GET /users/{id}` | 200/201 | 404, 409 e-mail, 422 |
| `POST /loans` — выдать книгу | 201 | 404, 409 нет свободных / уже у читателя, 422 |
| `GET /loans?status=active\|overdue\|returned&user_id`, `GET /loans/{id}` | 200 | 404, 422 |
| `PATCH /loans/{id}` `{"returned": true}` — вернуть | 200 | 404, 409 уже возвращена |

Изменения контракта относительно ЛР 7 (из-за 3NF): `copiesAvailable` теперь только в ответе и вычисляется (всего минус выданные), в POST/PATCH книги не принимается; в ответе добавлен `genres`; DELETE книги с историей выдач — 409.
