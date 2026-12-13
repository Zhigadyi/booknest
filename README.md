# BookNest

Электронная библиотека: каталог книг, выдача и возврат, роли читателя и библиотекаря.
Клиент (React) работает только со своим API (FastAPI + PostgreSQL); в разработке запросы к `/api` проксирует Vite.

## Стек
- **Backend** (`backend/`): Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, PostgreSQL 16, JWT (PyJWT) + bcrypt.
- **Клиент** (`client/`): React 19, TypeScript (strict), Vite, react-router, react-hook-form + Zod.
- **Тесты**: pytest (backend), `node:test` (чистая логика клиента), Vitest + Testing Library (компоненты), Playwright (один e2e).
- `db/` — схема, seed, запросы; `docs/` — контракты и отчёты по ЛР. Каталоги `src/`, `styles/`, `*.html` в корне — ранние ЛР 1–4 (на Open Library), в приложении не участвуют.

## Схема БД
```mermaid
erDiagram
    authors ||--o{ books : "1:N"
    books ||--o{ book_genres : ""
    genres ||--o{ book_genres : ""
    users ||--o| profiles : "1:1"
    users ||--o{ loans : ""
    books ||--o{ loans : ""
```
Таблицы: `authors`, `genres`, `books` (ISBN уникален, `copies_total`), `book_genres`, `users` (роль `member`/`librarian`, хеш пароля), `profiles`, `loans` (`returned_at` пуст — книга на руках).
Число доступных экземпляров не хранится: считается как `copies_total` минус активные выдачи. Полная диаграмма — `db/er.png`, DDL — `backend/migrations/`.

## Переменные окружения
Все адреса, порты и секреты берутся из окружения; в коде их нет. Шаблоны: `backend/.env.example` и `client/.env.example` (реальные `.env` не коммитятся).

| Где | Переменная | Назначение |
|---|---|---|
| backend | `BOOKNEST_DATABASE_URL` | DSN рабочей БД (обязательна) |
| backend | `BOOKNEST_SECRET_KEY` | ключ подписи токенов, ≥32 символов (обязателен): `openssl rand -hex 32` |
| backend | `BOOKNEST_CORS_ORIGINS` | JSON-массив источников (при прокси не нужен, но задан) |
| backend | `BOOKNEST_ACCESS_TOKEN_MINUTES`, `BOOKNEST_REFRESH_TOKEN_DAYS` | время жизни токенов |
| backend | `BOOKNEST_LOGIN_MAX_ATTEMPTS`, `…_PER_IP`, `BOOKNEST_LOGIN_WINDOW_SECONDS` | ограничение попыток входа |
| backend | `BOOKNEST_LOG_LEVEL`, `BOOKNEST_SQL_ECHO` | логирование |
| backend | `BOOKNEST_TEST_DATABASE_URL` | **отдельная** БД для pytest |
| client | `VITE_DEV_PROXY_TARGET` | куда dev-сервер Vite проксирует `/api` (адрес backend) |
| client | `VITE_API_BASE` | базовый путь API (по умолчанию относительный `/api/v1`) |
| e2e | `E2E_BASE_URL`, `E2E_LIBRARIAN_EMAIL`, `E2E_LIBRARIAN_PASSWORD` | для Playwright |

## Запуск в Docker
Нужен только Docker с плагином Compose. Два шага:
```bash
cp .env.example .env     # заполните POSTGRES_PASSWORD (openssl rand -hex 16) и BOOKNEST_SECRET_KEY (openssl rand -hex 32)
docker compose up -d --build
```
Приложение: **http://localhost:8080** (порт — `WEB_PORT`). Снаружи опубликован только он: Nginx отдаёт собранную статику и проксирует `/api` на сервис `api`; сам API и БД наружу не публикуются, сервисы обращаются друг к другу по имени (`db`, `api`).

- Миграции применяются при каждом старте `api` (`backend/docker-entrypoint.sh`); `api` стартует только после healthcheck БД.
- Данные PostgreSQL лежат в именованном томе `booknest_pgdata`: `docker compose down` их сохраняет, `docker compose down -v` — удаляет.
- Демо-данные (необязательно): `docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/seed.sql`
- Библиотекарь: `docker compose exec api python scripts/create_user.py librarian@example.com "Библиотекарь"` (пароль спросит интерактивно).
- Таблицы: `docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt"'`.
- Тесты в контейнере (код выхода = код выхода pytest): `docker compose --profile test run --rm api-tests`.
- Логи: `docker compose logs -f api`; `request_id` из ошибки ищется в них через `grep`.

## Публичное развёртывание (ЛР 12)
**Адрес:** `https://<ВПИШИТЕ-ВАШ-ДОМЕН>` (заполняется после развёртывания).
**Тестовые учётные записи** (создаёт `deploy/seed-demo.sh`, значения по умолчанию из `.env.example`; только для демо-базы):

| Роль | E-mail | Пароль |
|---|---|---|
| Библиотекарь | `librarian@booknest.example` | `DemoLibrarian2026` |
| Читатель | `reader@booknest.example` | `DemoReader2026` |

Подготовка сервера, HTTPS, обновление, резервные копии и диагностика — в [`docs/deployment.md`](docs/deployment.md).

### Переменные окружения Docker (`.env`)
| Переменная | Назначение |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | учётные данные и имя БД; пароль — без символов `@ : / ? # %` |
| `BOOKNEST_SECRET_KEY` | ключ подписи токенов, ≥32 символов |
| `WEB_PORT` | внешний порт приложения (по умолчанию 8080; на сервере порты 80/443 задаёт `docker-compose.prod.yml`) |
| `DOMAIN`, `LETSENCRYPT_EMAIL` | только сервер: домен и e-mail для Let's Encrypt |
| `DEMO_LIBRARIAN_EMAIL/PASSWORD`, `DEMO_READER_EMAIL/PASSWORD` | демо-учётные записи (`deploy/seed-demo.sh`) |
| `BOOKNEST_CORS_ORIGINS`, `BOOKNEST_LOG_LEVEL`, `BOOKNEST_ACCESS_TOKEN_MINUTES`, `BOOKNEST_REFRESH_TOKEN_DAYS` | необязательные настройки backend |

CI (`.github/workflows/ci.yml`) на каждый Pull Request: линтер и типы, миграции и pytest на PostgreSQL, сборка и тесты клиента, сборка образов и проверка запуска через compose.

## Запуск без Docker (разработка)
Нужны Python 3.12+, Node 20+, PostgreSQL 16.
```bash
# 1. backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # впишите пароль БД и BOOKNEST_SECRET_KEY
createdb booknest
alembic upgrade head            # схема создаётся только миграциями
psql -d booknest -f ../db/seed.sql
python scripts/create_user.py librarian@example.com "Библиотекарь"   # пароль спросит интерактивно; роль librarian
uvicorn app.main:app_factory --factory --reload --port 8000

# 2. клиент (второй терминал)
cd client
cp .env.example .env
npm install
npm run dev                     # адрес выведет Vite (по умолчанию http://localhost:5173)
```
Сквозной сценарий в интерфейсе: «Войти» → «Зарегистрироваться» → вход → каталог → (библиотекарь) «Добавить книгу» → «Редактировать» → (читатель) открыть книгу → «Взять книгу» → «Мои выдачи» → «Вернуть» → «Выйти».
Роль библиотекаря выдаётся только скриптом `create_user.py`: регистрация всегда создаёт читателя.

## Запуск тестов
```bash
# backend (без БД выполняются тесты сервисов, схем, ядра; API-тесты пропускаются)
cd backend && pytest -q
# API-тесты на отдельной БД (создайте пустую: createdb booknest_test, затем alembic upgrade head с ней)
BOOKNEST_DATABASE_URL=postgresql+psycopg://…/booknest_test BOOKNEST_SECRET_KEY=… alembic upgrade head
BOOKNEST_TEST_DATABASE_URL=postgresql+psycopg://…/booknest_test pytest -q tests/test_db_api.py
pytest --cov=app --cov-report=term-missing     # отчёт покрытия (нужен pytest-cov)

# клиент
cd client
npm test            # логика: node:test
npm run test:ui     # компоненты: vitest run (jsdom, поиск по роли и подписи)
npx playwright test # e2e; нужны запущенные backend и клиент и E2E_* переменные
```
Изоляция API-тестов: база очищается и заполняется seed один раз на сессию, каждый тест идёт во внешней транзакции, которая откатывается (`commit()` приложения закрывает только SAVEPOINT) — порядок тестов не важен, повторный прогон даёт тот же результат.

## Ошибки и диагностика
Любая ошибка API: `{"code","message","details","request_id"}`. Тот же `request_id` приходит в заголовке `X-Request-ID` и стоит в каждой строке лога сервера (`[request_id]`); клиент показывает его в тексте ошибки. Чтобы найти запрос в логе: `grep <request_id> лог`.
