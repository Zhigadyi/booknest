-- Заведомо некорректные операции: каждая должна упасть. Запуск: psql -d booknest -f db/constraint_checks.sql
-- (без ON_ERROR_STOP: нужно увидеть все сообщения)
\set VERBOSITY default

\echo '1. Дубль ISBN (UNIQUE books_isbn_key)'
INSERT INTO books (title, author_id, isbn, year, pages, copies_total)
SELECT 'Копия Дюны', author_id, isbn, 2000, 100, 1 FROM books WHERE title = 'Дюна';

\echo '2. Срок возврата раньше выдачи (CHECK loans_due_after)'
INSERT INTO loans (book_id, user_id, loaned_at, due_at)
VALUES (1, 1, now(), now() - interval '1 day');

\echo '3. Книга несуществующего автора (FOREIGN KEY books_author_fk)'
INSERT INTO books (title, author_id, isbn, year, pages, copies_total)
VALUES ('Сирота', 9999, '9780000000002', 2000, 100, 1);

\echo '4. Удаление автора, у которого есть книги (ON DELETE RESTRICT)'
DELETE FROM authors WHERE name = 'Фрэнк Герберт';

\echo '5. Вторая активная выдача той же книги тому же читателю (частичный UNIQUE-индекс)'
INSERT INTO loans (book_id, user_id, due_at)
SELECT book_id, user_id, now() + interval '7 days' FROM loans WHERE returned_at IS NULL LIMIT 1;

\echo '6. ISBN не из 13 цифр (CHECK books_isbn_digits)'
INSERT INTO books (title, author_id, isbn, year, pages, copies_total)
VALUES ('Плохой ISBN', 1, 'ABC', 2000, 100, 1);

\echo '7. Контраст: удаление пользователя с профилем и без выдач каскадно убирает профиль (ON DELETE CASCADE)'
BEGIN;
INSERT INTO profiles (user_id, phone) SELECT id, '+79001110009' FROM users WHERE email = 'kira.volkova@example.com';
SELECT count(*) AS profiles_before FROM profiles WHERE user_id = (SELECT id FROM users WHERE email = 'kira.volkova@example.com');
DELETE FROM users WHERE email = 'kira.volkova@example.com';
SELECT count(*) AS profiles_after FROM profiles WHERE phone = '+79001110009';
ROLLBACK;
