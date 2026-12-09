-- 12 запросов к схеме BookNest. Запуск: psql -d booknest -f db/queries.sql
\pset null '∅'

\echo '--- Q1. Каталог с агрегатами: автор, жанры, на руках, доступно'
SELECT b.id, b.title, a.name AS author,
       string_agg(g.name, ', ' ORDER BY bg.is_primary DESC, g.name) AS genres,
       b.copies_total,
       (SELECT count(*) FROM loans l WHERE l.book_id = b.id AND l.returned_at IS NULL) AS on_hand,
       b.copies_total - (SELECT count(*) FROM loans l WHERE l.book_id = b.id AND l.returned_at IS NULL) AS available
FROM books b
JOIN authors a ON a.id = b.author_id
JOIN book_genres bg ON bg.book_id = b.id
JOIN genres g ON g.id = bg.genre_id
GROUP BY b.id, a.name
ORDER BY b.title, b.id
LIMIT 10;

\echo '--- Q2. Просроченные выдачи: кто, что, на сколько дней'
SELECT l.id, u.full_name, b.title, l.due_at::date AS due, (now()::date - l.due_at::date) AS days_overdue
FROM loans l
JOIN users u ON u.id = l.user_id
JOIN books b ON b.id = l.book_id
WHERE l.returned_at IS NULL AND l.due_at < now()
ORDER BY days_overdue DESC, l.id;

\echo '--- Q3. Топ авторов по числу выдач их книг'
SELECT a.name, count(l.id) AS loans_count
FROM authors a
LEFT JOIN books b ON b.author_id = a.id
LEFT JOIN loans l ON l.book_id = b.id
GROUP BY a.id
ORDER BY loans_count DESC, a.name
LIMIT 3;

\echo '--- Q4. Читатели без выдач'
SELECT u.id, u.full_name, u.email
FROM users u
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.user_id = u.id)
ORDER BY u.id;

\echo '--- Q5. Статистика по жанрам: книг, выдач, средний объём'
SELECT g.name AS genre, count(DISTINCT bg.book_id) AS books, count(l.id) AS loans,
       round(avg(b.pages)) AS avg_pages
FROM genres g
LEFT JOIN book_genres bg ON bg.genre_id = g.id
LEFT JOIN books b ON b.id = bg.book_id
LEFT JOIN loans l ON l.book_id = b.id
GROUP BY g.id
ORDER BY loans DESC, g.name;

\echo '--- Q6. Пагинация (страница 2, размер 5) со стабильным порядком: ORDER BY title, id'
SELECT id, title, year
FROM books
ORDER BY title, id
LIMIT 5 OFFSET 5;

\echo '--- Q7. Книги, которые можно взять сейчас (доступно > 0), больше всего экземпляров первыми'
SELECT b.id, b.title, b.copies_total - count(l.id) AS available
FROM books b
LEFT JOIN loans l ON l.book_id = b.id AND l.returned_at IS NULL
GROUP BY b.id
HAVING b.copies_total - count(l.id) > 0
ORDER BY available DESC, b.title, b.id
LIMIT 5;

\echo '--- Q8. Читатели с несколькими книгами на руках'
SELECT u.full_name, count(*) AS on_hand
FROM loans l JOIN users u ON u.id = l.user_id
WHERE l.returned_at IS NULL
GROUP BY u.id
HAVING count(*) > 1
ORDER BY on_hand DESC, u.full_name;

\echo '--- Q9. Книги, которые никогда не выдавались'
SELECT b.id, b.title
FROM books b
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.book_id = b.id)
ORDER BY b.title
LIMIT 5;

\echo '--- Q10. Выдачи по месяцам'
SELECT date_trunc('month', loaned_at)::date AS month, count(*) AS loans
FROM loans
GROUP BY 1
ORDER BY 1;

\echo '--- Q11. Рейтинг книг по выдачам внутри основного жанра (оконная функция)'
SELECT genre, title, loans, rank
FROM (
    SELECT g.name AS genre, b.title, count(l.id) AS loans,
           rank() OVER (PARTITION BY g.id ORDER BY count(l.id) DESC) AS rank
    FROM books b
    JOIN book_genres bg ON bg.book_id = b.id AND bg.is_primary
    JOIN genres g ON g.id = bg.genre_id
    LEFT JOIN loans l ON l.book_id = b.id
    GROUP BY g.id, b.id
) t
WHERE rank <= 2 AND loans > 0
ORDER BY genre, rank, title;

\echo '--- Q12. Средний срок чтения возвращённых книг и доля возвращённых в срок, по читателям'
SELECT u.full_name,
       count(*) AS returned,
       round(avg(extract(epoch FROM l.returned_at - l.loaned_at) / 86400)::numeric, 1) AS avg_days,
       round(100.0 * count(*) FILTER (WHERE l.returned_at <= l.due_at) / count(*)) AS on_time_pct
FROM loans l JOIN users u ON u.id = l.user_id
WHERE l.returned_at IS NOT NULL
GROUP BY u.id
ORDER BY on_time_pct, u.full_name;
