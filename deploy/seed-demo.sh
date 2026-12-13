#!/usr/bin/env bash
# Демонстрационные данные и две учётные записи (библиотекарь и читатель) для проверяющего. Безопасен для повторного запуска.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
DC="docker compose -f docker-compose.yml -f docker-compose.prod.yml"
: "${DEMO_LIBRARIAN_EMAIL:?}" "${DEMO_LIBRARIAN_PASSWORD:?}" "${DEMO_READER_EMAIL:?}" "${DEMO_READER_PASSWORD:?}"

books=$($DC exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tA -c "SELECT count(*) FROM books"')
if [ "$books" = "0" ]; then
  $DC exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < db/seed.sql
  echo "Демо-данные загружены."
else
  echo "В базе уже есть книги ($books) — seed пропущен."
fi

make_user() {  # email, имя, роль, переменная с паролем
  $DC exec -T -e "PW=${!4}" api python scripts/create_user.py "$1" "$2" --role "$3" --password-env PW 2>&1 \
    | tail -1 | sed 's/.*IntegrityError.*/уже существует: '"$1"'/' || true
}
make_user "$DEMO_LIBRARIAN_EMAIL" "Демо Библиотекарь" librarian DEMO_LIBRARIAN_PASSWORD
make_user "$DEMO_READER_EMAIL" "Демо Читатель" member DEMO_READER_PASSWORD
