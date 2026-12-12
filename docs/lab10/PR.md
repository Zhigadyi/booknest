# ЛР 10 — Full-Stack интеграция и тестирование

Ветка `lab-10/integration` → `main`.

## Что сделано
- **Клиент только со своим API.** Open Library убран из каталога; `api/books.ts`, `authors.ts`, `loans.ts` работают по контракту backend (camelCase тела, snake_case query, PATCH вместо PUT, `authorId` вместо строки автора, `copiesAvailable` только для чтения).
- **Dev-proxy и относительный URL**: `VITE_API_BASE=/api/v1`, `VITE_DEV_PROXY_TARGET` — в `client/.env.example`; в коде адресов/портов нет.
- **Единый формат ошибки** `{code, message, details, request_id}` для 401/403/404/405/409/422/429/500 (обработчики AppError, RequestValidationError, HTTPException, Exception). В 422 из details убраны `input`/`ctx` (там могли быть присланные пароли), в 500 — только общий текст.
- **request_id**: middleware берёт безопасный `X-Request-ID` клиента или генерирует, кладёт в ContextVar, пишет в каждую строку лога `[request_id]`, возвращает в заголовке и в теле ошибки.
- **Клиент**: разбор единого формата (`ApiError.serverMessage/requestId`), текст ошибки с номером запроса; 422 → поля формы по `details`, 409 → сообщение сервера у ISBN; 401 → однократное обновление токена → `/login` с возвратом на исходную страницу (ЛР 9, покрыто тестами).
- **Состояния загрузка/успех/пусто/ошибка**: каталог, форма (загрузка авторов/книги), детали, «Мои выдачи».
- **Выдача и возврат в интерфейсе**: «Взять книгу» на странице книги (409 — сообщение сервера), «Мои выдачи» с кнопкой «Вернуть».
- README (стек, схема БД, переменные окружения, запуск, тесты), полный `backend/.env.example`.

## Тесты
Backend (`pytest -q` без БД):
```
ssssssssssssss.......................................................... [ 88%]
...................                                                      [100%]
145 passed, 18 skipped in 0.42s
```
API-тесты (`tests/test_db_api.py`, 18 шт.: 201, 401, 403, 404, 409 на последний экземпляр, 422, единый формат ошибки, сквозной сценарий) идут на отдельной БД: очистка и seed один раз на сессию, каждый тест — во внешней транзакции с откатом (SAVEPOINT); пара `test_isolation_a/b` показывает независимость от порядка.

Клиент (`npm test`, node:test):
```
# tests 41
# pass 41
# fail 0
```
Компонентные тесты Vitest + Testing Library (`npm run test:ui`): форма входа и форма книги, элементы ищутся по роли и подписи.

## Честные оговорки (чего не удалось выполнить в среде разработки)
Среда без доступа к PyPI/npm и без Docker: **не запускались** (1) 18 API-тестов на PostgreSQL — нет fastapi/sqlalchemy/httpx; (2) Vitest-тесты компонентов и Playwright e2e — нет vitest/jsdom/RTL; (3) `pytest --cov`; (4) сквозной прогон в браузере и запись сценария; (5) `npm run build`, eslint. Проверено: pytest-набор без БД, ядро формата ошибок и request_id (middleware, error_body), логика клиента на node:test, `tsc` по заглушкам типов, ruff/mypy, чистый клон. Перед сдачей на своей машине выполните шаги из README и приложите вывод `pytest -q` и `npm run test:ui`.

## Дополнительно
Уже было: ErrorBoundary. Добавлен e2e Playwright (`client/e2e/flow.spec.ts`). Не сделано: оптимистичное обновление, отчёт покрытия.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
