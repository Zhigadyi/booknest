-- Два индекса. Применять после замеров «до» (см. docs/lab8a/explain.txt).
-- 1) Частичный индекс «книги на руках по сроку»: запрос просроченных выдач читает только строки с returned_at IS NULL
--    (~3% таблицы), а не всю историю.
CREATE INDEX loans_active_due_idx ON loans (due_at) WHERE returned_at IS NULL;
-- 2) Индекс по внешнему ключу loans.book_id: PostgreSQL не создаёт его сам. Нужен для истории выдач книги и проверки
--    ON DELETE RESTRICT при удалении книги (иначе каждая проверка — полный просмотр loans); уникальный индекс
--    (user_id, book_id) начинается с user_id и для поиска по book_id почти бесполезен.
CREATE INDEX loans_book_id_idx ON loans (book_id);
