# ЛР 11 — Контейнеризация

Ветка `lab-11/docker` → `main`.

## Что сделано
- `backend/Dockerfile`: зависимости (`requirements.txt`) ставятся до копирования кода; рабочий образ запускается от пользователя `app` (uid 10001); `docker-entrypoint.sh` выполняет `alembic upgrade head`, затем `uvicorn` (с `--proxy-headers`, чтобы лимит входа видел IP клиента, а не Nginx). Есть стадия `test` для профиля тестов.
- `client/Dockerfile`: multi-stage — Node собирает `dist`, итоговый образ — `nginx:alpine` только со статикой. `client/nginx.conf`: `/api/` → `proxy_pass http://api:8000`, остальное — `try_files … /index.html` (прямые ссылки `/books/42` и F5 не дают 404), передаётся `X-Request-ID`.
- `docker-compose.yml`: `db` (именованный том `pgdata`, healthcheck `pg_isready`), `api` (`depends_on: service_healthy`, порт только `expose`), `web` (единственный публикуемый порт `WEB_PORT`, `depends_on: api healthy`), `restart: unless-stopped`. Все секреты и параметры — из `.env` (`${VAR:?…}` — compose не стартует без обязательных значений); БД адресуется по имени сервиса `db`.
- Профиль `test`: `docker compose --profile test run --rm api-tests` — отдельная БД `test-db`, миграции, `pytest`; код выхода команды равен коду выхода pytest.
- `.dockerignore` в обоих контекстах (node_modules, .git, .env, кэши, e2e, dist).
- CI `.github/workflows/ci.yml` (на каждый PR): backend (ruff, mypy, миграции, pytest с сервисом PostgreSQL — включая API-тесты ЛР 10), client (сборка, eslint, `npm test`, `npm run test:ui`), docker (сборка образов, `up -d --wait`, проверка `/healthz`, `/api/v1/books`, `/books/42` = 200).
- README: раздел «Запуск в Docker» и таблица переменных.

## Как проверить
```
cp .env.example .env   # заполнить POSTGRES_PASSWORD и BOOKNEST_SECRET_KEY
docker compose down -v && docker compose up -d --build
docker compose ps && docker images
curl -i localhost:8080/books/42        # 200, index.html
docker compose down && docker compose up -d   # данные на месте
```

## Честные оговорки
В среде, где я работал, был Docker, но доступ к Docker Hub закрыт, поэтому **ни один образ не собирался и compose не запускался**. Проверено только: `docker compose config` (файл валиден, подстановка переменных и `service_healthy` разворачиваются как задумано), YAML compose и workflow разбираются, `check_secrets.sh` не находит секретов. **Не проверено и нужно сделать у себя:** сборка образов (`npm run build` внутри Docker впервые выполняется на реальных зависимостях; `package-lock.json` в репозитории нет, поэтому используется `npm install`), запуск с нуля, сохранность данных после `down/up`, `nginx -t`, зелёный CI, размеры образов (`docker images` — приложите вывод; ожидание: клиент заведомо ниже 100 МБ за счёт `nginx:alpine`). Рекомендую закоммитить `package-lock.json` после первого `npm install` и перейти на `npm ci`.

Не сделаны дополнительные задания: публикация в GHCR, `docker-compose.override.yml`, замер образа backend.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
