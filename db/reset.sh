#!/usr/bin/env bash
# Пересоздаёт базу с нуля: удалить → создать → схема → данные. Параметры подключения — стандартные PG* переменные.
set -euo pipefail
DB="${1:-booknest}"
cd "$(dirname "$0")"
dropdb --if-exists "$DB"
createdb "$DB"
psql -q -v ON_ERROR_STOP=1 -d "$DB" -f schema.sql -f seed.sql
echo "База $DB готова: $(psql -At -d "$DB" -c 'select count(*) from books') книг, $(psql -At -d "$DB" -c 'select count(*) from loans') выдач"
