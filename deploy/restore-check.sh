#!/usr/bin/env bash
# Проверка копии: восстановление дампа в ОТДЕЛЬНУЮ тестовую базу (рабочая не затрагивается) и сверка числа строк.
# Использование: bash deploy/restore-check.sh backups/booknest-....dump
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
FILE="${1:?укажите файл дампа}"
[ -s "$FILE" ] || { echo "Файл не найден или пуст: $FILE" >&2; exit 1; }
DC="docker compose -f docker-compose.yml"
q() { $DC exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -v ON_ERROR_STOP=1 -tA -d $1 $2"; }
counts() {  # три запроса подряд, результат в одну строку
  q "$1" "-c 'SELECT count(*) FROM books' -c 'SELECT count(*) FROM users' -c 'SELECT count(*) FROM loans'" | paste -sd' ' | sed 's/^/books users loans = /'
}

q postgres "-c 'DROP DATABASE IF EXISTS restore_check' -c 'CREATE DATABASE restore_check'" >/dev/null
$DC exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d restore_check --no-owner --exit-on-error' < "$FILE"
echo "В копии:    $(counts restore_check)"
echo "В рабочей:  $(counts '"$POSTGRES_DB"')"
q postgres "-c 'DROP DATABASE restore_check'" >/dev/null
echo "Восстановление проверено (тестовая база удалена)."
