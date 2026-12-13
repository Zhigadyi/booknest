#!/usr/bin/env bash
# Резервная копия БД: сжатый дамп формата custom (pg_restore умеет выборочное восстановление).
# Использование: bash deploy/backup.sh [метка]. Хранит последние KEEP копий (по умолчанию 14). По расписанию: см. docs/deployment.md.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
DIR="${BACKUP_DIR:-backups}"
KEEP="${BACKUP_KEEP:-14}"
LABEL="${1:-daily}"
mkdir -p "$DIR"
FILE="$DIR/booknest-$(date +%Y%m%d-%H%M%S)-$LABEL.dump"
DC="docker compose -f docker-compose.yml"
$DC exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$FILE.part"
[ -s "$FILE.part" ] || { rm -f "$FILE.part"; echo "Дамп пуст — копия не создана" >&2; exit 1; }
mv "$FILE.part" "$FILE"
chmod 600 "$FILE"
ls -1t "$DIR"/booknest-*.dump | tail -n +$((KEEP + 1)) | xargs -r rm --
echo "Создана копия: $FILE ($(du -h "$FILE" | cut -f1))"
