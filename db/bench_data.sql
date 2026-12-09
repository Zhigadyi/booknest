-- Большой набор для замеров индексов (только база bench): 300 тыс. выдач.
INSERT INTO authors (name) SELECT 'Автор ' || g FROM generate_series(1, 1000) g;
INSERT INTO books (title, author_id, isbn, year, pages, copies_total)
SELECT 'Книга ' || g, 1 + g % 1000,
       lpad((9780000000000 + g)::text, 13, '0'), 1900 + g % 120, 100 + g % 500, 3
FROM generate_series(1, 20000) g;
INSERT INTO users (email, full_name) SELECT 'u' || g || '@example.com', 'Читатель ' || g FROM generate_series(1, 5000) g;
-- 300 тыс. выдач: 97% возвращены, остальные на руках, часть просрочена
INSERT INTO loans (book_id, user_id, loaned_at, due_at, returned_at)
SELECT 1 + (g * 7) % 20000, 1 + (g * 13 + g / 20000) % 5000,
       now() - (g % 700 || ' days')::interval,
       now() - (g % 700 || ' days')::interval + interval '14 days',
       CASE WHEN g % 100 < 97 THEN now() - (g % 700 || ' days')::interval + interval '10 days' END
FROM generate_series(1, 300000) g
ON CONFLICT DO NOTHING;
ANALYZE;
