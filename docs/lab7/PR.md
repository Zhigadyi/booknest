# ЛР 7: REST API на FastAPI (книги и авторы, CRUD в памяти)

## Что сделано
- Ветка `lab-7/api`, каталог `backend/`: `app/{main,config}.py`, `schemas/`, `routers/`, `repositories/`, `core/`. `main.py` — 32 строки (лимит 60), фабрика `create_app(settings, store)`.
- Ресурсы books и authors: список (поиск `q`, `genre`, `available_only`, многопольная `sort`, `page/size`, конверт `{items,total,page,size}`), POST (201/409/422), GET, PATCH (только переданные поля), DELETE (204 без тела/404); `GET /authors/{id}/books`; `GET /health`.
- Схемы Create/Update/Read; у каждого эндпоинта `response_model` и `status_code`; валидация только Pydantic (3 пользовательских валидатора + 2 модельных).
- Пагинация — зависимость `pagination_params`, используется в 3 списках. Middleware логирования со временем (`x-process-time-ms`). Единый формат ошибок, клиенту не уходит текст исключений Python (500 → общее сообщение, подробности в лог).
- Хранилище не глобальная переменная: `Store` в `app.state`, подменяется в тестах. Данные в памяти (БД — ЛР 8).
- Доп. задания: многопольная сортировка с валидацией (422 при неизвестном/повторном поле), единый формат ошибки.
- Документы: `docs/api-design.md`, `backend/README.md`, `docs/lab7/api-collection.json` (Postman, 8 запросов), `requirements.txt` с точными версиями.

## Как проверить
```
cd backend && pip install -r requirements-dev.txt
uvicorn app.main:app --reload     # http://localhost:8000/docs
pytest && ruff check . && mypy app
python scripts/export_openapi.py
```

## Сценарии в Swagger UI
| № | Сценарий | Запрос | Ожидание |
|---|---|---|---|
| 1 | Создание | POST /books, ISBN `978-1-4028-9462-6` | 201, `isbn` без дефисов |
| 2 | Дубль ISBN | тот же POST ещё раз | 409 `{"detail":"Книга с таким ISBN уже существует"}` |
| 3 | Нарушение ограничения | POST с `year: 1000`, `isbn: "1"` | 422, список ошибок по полям |
| 4 | Чтение | GET /books/1 | 200 |
| 5 | Частичное обновление | PATCH /books/1 `{"copiesAvailable":0}` | 200, остальные поля не изменились |
| 6 | Удаление | DELETE /books/3, затем GET /books/3 | 204 без тела, затем 404 |

Скриншот Swagger UI: _добавить в PR вручную_ (см. ниже).

## ⚠ Честно о проверке
- В среде разработки недоступны PyPI/DNS, **FastAPI и httpx не были установлены и ни разу не запускались**. Поэтому:
  - **`openapi.json` не сгенерирован** — запустите `python scripts/export_openapi.py` и закоммитьте файл;
  - **скриншот Swagger UI не снят**; HTTP-слой (`routers/`, `main.py`, `core/deps.py`, `core/handlers.py`) проверен только `ruff`, `mypy` и тестами исходников (`test_contract.py`), но **не запускался**; `tests/test_api.py` (10 HTTP-сценариев) написан, но пропускался и ни разу не выполнен;
  - **версии в `requirements.txt` не проверялись установкой**; если `pip` их не найдёт — поставьте актуальные и зафиксируйте через `pip freeze`.
- Реально выполнено: 52 теста `pytest` (схемы на настоящем pydantic 2.13, репозитории, пагинация, сортировка, middleware через ASGI, контрактные проверки), `ruff check` и `ruff format --check`, `mypy app` с `--ignore-missing-imports`.
- Возможны мелкие ошибки на стыке с FastAPI (например, поведение 204 или форма `detail` в 422): первым делом прогнать `pytest tests/test_api.py`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
