# BookNest API (ЛР 7–9)

REST API каталога на FastAPI + SQLAlchemy 2.0 + PostgreSQL. Слои: `routers → services → repositories`;
правила предметной области — в `services/`, SQL — только в `repositories/`.

## Запуск с нуля
```
cd backend
python -m venv .venv && source .venv/bin/activate            # Python 3.12+
pip install -r requirements-dev.txt
cp .env.example .env                                           # DSN и BOOKNEST_SECRET_KEY (openssl rand -hex 32); файл не коммитится
createdb booknest                                              # или: dropdb --if-exists booknest && createdb booknest
alembic upgrade head                                           # схема создаётся только миграциями
psql -d booknest -f ../db/seed.sql                             # демо-данные (читатели без пароля — войти не могут)
python scripts/create_user.py librarian@example.com "Библиотекарь"   # пароль спросит интерактивно; роль librarian
uvicorn app.main:app_factory --factory --reload --port 8000    # http://localhost:8000/docs
```
Откат: `alembic downgrade -1` (убирает индексы ревизии 0002), `alembic downgrade base` (удаляет таблицы).

## Проверки
```
pytest                                    # сервисы (фейки), схемы, ядро, контракт слоёв, middleware
BOOKNEST_TEST_DATABASE_URL=postgresql+psycopg://...  pytest tests/test_db_api.py   # API-тесты на отдельной PostgreSQL (база очищается; тесты идут в откатываемой транзакции)
ruff check . && ruff format --check . && mypy app
python scripts/export_openapi.py          # backend/openapi.json
python scripts/check_migrations_sql.py    # SQL миграций на живой PostgreSQL без alembic (psql в PATH)
python scripts/check_models_vs_db.py DB   # сверка моделей со схемой БД
BOOKNEST_SQL_ECHO=true python scripts/sql_log_demo.py   # логи SQL и число запросов (N+1)
```

## Настройки (BOOKNEST_*, см. `.env.example`)
`DATABASE_URL`, `SECRET_KEY` (оба обязательны, значений по умолчанию нет), `CORS_ORIGINS` (JSON-массив явных источников), `ACCESS_TOKEN_MINUTES` (15–30), `REFRESH_TOKEN_DAYS` (1–7), `LOGIN_MAX_ATTEMPTS`, `LOGIN_MAX_ATTEMPTS_PER_IP`, `LOG_LEVEL`, `SQL_ECHO`.

## Эндпоинты (префикс `/api/v1`, кроме `/health`)
| Метод и путь | Успех | Ошибки |
|---|---|---|
| `GET /health` | 200 | — |
| `POST /auth/register` | 201 | 409 e-mail, 422 |
| `POST /auth/token` (форма `username`=e-mail, `password`) | 200 `{access_token, refresh_token, token_type}` | 401 (одно сообщение на любую причину), 429 |
| `POST /auth/refresh` `{refresh_token}` | 200 новый access | 401 |
| `GET /auth/me` | 200 | 401 |
| `GET /books?q&genre&available_only&sort&page&size` (открыт всем) | 200 `{items,total,page,size}` | 422 |
| `POST /books` (librarian) | 201 | 401, 403, 409 ISBN, 422 |
| `GET/PATCH /books/{id}` | 200 | 404, (PATCH) 409, 422 |
| `DELETE /books/{id}` (librarian) | 204 | 401, 403, 404, 409 если есть история выдач |
| `GET/POST /authors`, `GET/PATCH/DELETE /authors/{id}`, `GET /authors/{id}/books` | 200/201/204 | 404, 409, 422 |
| `GET /users` (librarian), `GET /users/{id}` (свой или librarian) | 200 | 401, 403, 404, 422 |
| `POST /loans` — выдать книгу (member — себе, librarian — читателю с `userId`) | 201 | 401, 403, 404, 409 нет свободных / уже у читателя, 422 |
| `GET /loans?status=active\|overdue\|returned&user_id`, `GET /loans/{id}` (member — только свои, чужие 404) | 200 | 401, 404, 422 |
| `PATCH /loans/{id}` `{"returned": true}` — вернуть | 200 | 401, 404, 409 уже возвращена |

Изменения контракта относительно ЛР 7 (из-за 3NF): `copiesAvailable` теперь только в ответе и вычисляется (всего минус выданные), в POST/PATCH книги не принимается; в ответе добавлен `genres`; DELETE книги с историей выдач — 409.

Безопасность: `docs/security-review.md` (15 пунктов с привязкой к коду и тестам), `backend/scripts/check_secrets.sh` (секреты в репозитории и истории).
