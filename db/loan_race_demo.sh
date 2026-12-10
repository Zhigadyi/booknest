#!/usr/bin/env bash
# Демонстрация: два читателя одновременно берут ПОСЛЕДНИЙ экземпляр книги. Те же SQL-шаги, что выполняет LoanService.issue.
# Использование: db/loan_race_demo.sh [база]   (PG* переменные окружения заданы, база создана db/reset.sh)
set -uo pipefail
DB="${1:-booknest}"
BOOK=$(psql -At -d "$DB" -c "select id from books where copies_total = 1 and not exists (select 1 from loans where book_id = books.id) order by id limit 1")
U1=$(psql -At -d "$DB" -c "select id from users order by id offset 8 limit 1")
U2=$(psql -At -d "$DB" -c "select id from users order by id offset 9 limit 1")
echo "Книга $BOOK (1 экземпляр, на руках 0), читатели $U1 и $U2"

attempt() { # $1 = FOR UPDATE | "" ; $2 = читатель ; $3 = метка
  psql -q -At -v ON_ERROR_STOP=1 -d "$DB" <<SQL 2>&1 | sed "s/^/  [$3] /"
BEGIN;
SELECT 'книга прочитана' FROM books WHERE id = $BOOK $1;
DO \$\$
DECLARE busy int;
BEGIN
  SELECT count(*) INTO busy FROM loans WHERE book_id = $BOOK AND returned_at IS NULL;
  IF busy >= (SELECT copies_total FROM books WHERE id = $BOOK) THEN
    RAISE EXCEPTION '409: свободных экземпляров нет (на руках %)', busy;
  END IF;
  PERFORM pg_sleep(1.5);  -- «долгая» логика между проверкой и вставкой — окно гонки
  INSERT INTO loans (book_id, user_id, due_at) VALUES ($BOOK, $2, now() + interval '14 days');
END \$\$;
COMMIT;
SELECT 'выдача оформлена (201)';
SQL
}

for mode in "" "FOR UPDATE"; do
  psql -q -d "$DB" -c "delete from loans where book_id = $BOOK"
  echo; echo "=== ${mode:-БЕЗ блокировки}"
  attempt "$mode" "$U1" "A" & attempt "$mode" "$U2" "B" & wait
  echo "  итог: на руках по книге = $(psql -At -d "$DB" -c "select count(*) from loans where book_id = $BOOK and returned_at is null") при copies_total = 1"
done
psql -q -d "$DB" -c "delete from loans where book_id = $BOOK"
