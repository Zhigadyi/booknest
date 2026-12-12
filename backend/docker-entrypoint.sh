#!/bin/sh
# Старт контейнера: сначала миграции (идемпотентны — повторный запуск ничего не меняет), затем сервер.
set -e
alembic upgrade head
# --proxy-headers: настоящий IP клиента из X-Forwarded-For от Nginx (нужен лимиту попыток входа); порт API наружу не публикуется
exec uvicorn app.main:app_factory --factory --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'
