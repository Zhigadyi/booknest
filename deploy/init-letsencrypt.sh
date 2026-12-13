#!/usr/bin/env bash
# Первое получение сертификата Let's Encrypt (запускать из корня репозитория, после заполнения .env: DOMAIN, LETSENCRYPT_EMAIL).
# Проблема «курицы и яйца»: Nginx не стартует без сертификата, а сертификат выдают только по HTTP-проверке через Nginx.
# Решение: временный самоподписанный сертификат → старт Nginx → настоящий сертификат → перезагрузка Nginx.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
: "${DOMAIN:?задайте DOMAIN в .env}" "${LETSENCRYPT_EMAIL:?задайте LETSENCRYPT_EMAIL в .env}"
DC="docker compose -f docker-compose.yml -f docker-compose.prod.yml"
LIVE="deploy/certbot/conf/live/$DOMAIN"

if [ -f "$LIVE/fullchain.pem" ] && ! openssl x509 -in "$LIVE/fullchain.pem" -noout -issuer | grep -q "CN *= *localhost"; then
  echo "Сертификат для $DOMAIN уже есть. Продление выполняет контейнер certbot."; exit 0
fi

echo "== 1. Временный сертификат"
mkdir -p "$LIVE" deploy/certbot/www
openssl req -x509 -nodes -newkey rsa:2048 -days 1 -keyout "$LIVE/privkey.pem" -out "$LIVE/fullchain.pem" -subj "/CN=localhost" 2>/dev/null

echo "== 2. Запуск стека (db, api, web)"
$DC up -d --build web

echo "== 3. Удаление временного сертификата и запрос настоящего (webroot)"
rm -rf "deploy/certbot/conf/live/$DOMAIN" "deploy/certbot/conf/archive/$DOMAIN" "deploy/certbot/conf/renewal/$DOMAIN.conf"
$DC run --rm --entrypoint certbot certbot certonly --webroot -w /var/www/certbot \
  -d "$DOMAIN" --email "$LETSENCRYPT_EMAIL" --agree-tos --no-eff-email --non-interactive

echo "== 4. Перезагрузка Nginx с настоящим сертификатом и запуск продления"
$DC exec web nginx -s reload
$DC up -d certbot
echo "Готово: https://$DOMAIN"
