# BookNest API (ЛР 7)

REST API каталога на FastAPI. Данные хранятся в памяти (сбрасываются при перезапуске); БД — в ЛР 8.

## Запуск
```
cd backend
python -m venv .venv && source .venv/bin/activate      # Python 3.12+
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```
Swagger UI: http://localhost:8000/docs · ReDoc: /redoc · схема: /openapi.json

## Проверки
```
pytest                       # схемы, репозитории, middleware, контракт; HTTP-тесты (test_api.py) нужны fastapi+httpx
ruff check . && ruff format --check .
mypy app
python scripts/export_openapi.py        # backend/openapi.json
python scripts/make_collection.py       # docs/lab7/api-collection.json (Postman v2.1)
```

## Настройки (переменные окружения)
| Переменная | По умолчанию | Смысл |
|---|---|---|
| `BOOKNEST_LOG_LEVEL` | `INFO` | уровень логов |
| `BOOKNEST_SEED` | `1` | `0` — стартовать с пустым хранилищем |

## Эндпоинты (префикс `/api/v1`, кроме `/health`)
| Метод и путь | Успех | Ошибки |
|---|---|---|
| `GET /health` | 200 | — |
| `GET /books?q&genre&available_only&sort&page&size` | 200 `{items,total,page,size}` | 422 |
| `POST /books` | 201 | 409 дубль ISBN, 422 |
| `GET /books/{id}` | 200 | 404 |
| `PATCH /books/{id}` | 200 | 404, 409, 422 |
| `DELETE /books/{id}` | 204 без тела | 404 |
| `GET/POST /authors`, `GET/PATCH/DELETE /authors/{id}` | 200/201/204 | 404, 409 (у автора есть книги), 422 |
| `GET /authors/{id}/books` | 200 | 404, 422 |

Тела запросов и ответов — camelCase (`authorId`, `copiesAvailable`), параметры запроса — snake_case, как в задании.
Структура: `app/{main,config}.py`, `schemas/` (Create/Update/Read), `routers/`, `repositories/` (хранилище в памяти), `core/` (ошибки, пагинация, сортировка, зависимости, логирование).
