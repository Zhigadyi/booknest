#!/usr/bin/env bash
# Обновление на сервере:  bash deploy/deploy.sh   (git pull → пересборка → перезапуск; миграции применяет api при старте)
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "Нет .env — см. docs/deployment.md"; exit 1; }
set -a; . ./.env; set +a
case "${BOOKNEST_SECRET_KEY:-}" in
  ""|*CHANGE*|*change*) echo "BOOKNEST_SECRET_KEY не задан или оставлен из примера"; exit 1;;
esac
[ "${#BOOKNEST_SECRET_KEY}" -ge 32 ] || { echo "BOOKNEST_SECRET_KEY короче 32 символов"; exit 1; }
: "${DOMAIN:?задайте DOMAIN в .env}"

DC="docker compose -f docker-compose.yml -f docker-compose.prod.yml"
bash deploy/backup.sh pre-deploy          # страховка: дамп перед каждым обновлением
git pull --ff-only
$DC build
$DC up -d --wait --remove-orphans         # ждёт healthcheck; api при старте применяет alembic upgrade head
$DC ps
curl -fsS "https://$DOMAIN/health" && echo
echo "Версия: $(git rev-parse --short HEAD)"
