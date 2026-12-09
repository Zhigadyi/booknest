-- Наполнение: 5 авторов, 30 книг, 5 жанров, 10 пользователей (с профилями), 20 выдач.
-- Внешние ключи берутся подзапросами по естественным ключам (isbn, email, code), поэтому скрипт не зависит от значений id.
-- Даты выдач заданы относительно now(): просроченные остаются просроченными при любом запуске.

BEGIN;

INSERT INTO authors (name, birth_year, country, bio) VALUES
  ('Фрэнк Герберт', 1920, 'США', 'Автор цикла «Дюна».'),
  ('Аркадий Стругацкий', 1925, 'СССР', ''),
  ('Агата Кристи', 1890, 'Великобритания', 'Королева детектива.'),
  ('Станислав Лем', 1921, 'Польша', 'Философская фантастика.'),
  ('Лев Толстой', 1828, 'Россия', 'Классик русской литературы.');

INSERT INTO genres (code, name) VALUES
  ('fiction', 'Проза'),
  ('science_fiction', 'Фантастика'),
  ('detective', 'Детектив'),
  ('poetry', 'Поэзия'),
  ('science', 'Наука');

INSERT INTO books (title, author_id, isbn, year, pages, copies_total) VALUES
  ('Дюна', (SELECT id FROM authors WHERE name = 'Фрэнк Герберт'), '9783064061576', 1965, 612, 3),
  ('Мессия Дюны', (SELECT id FROM authors WHERE name = 'Фрэнк Герберт'), '9783064140769', 1969, 320, 2),
  ('Дети Дюны', (SELECT id FROM authors WHERE name = 'Фрэнк Герберт'), '9783064219953', 1976, 432, 2),
  ('Бог-император Дюны', (SELECT id FROM authors WHERE name = 'Фрэнк Герберт'), '9783064299146', 1981, 480, 1),
  ('Еретики Дюны', (SELECT id FROM authors WHERE name = 'Фрэнк Герберт'), '9783064378339', 1984, 520, 2),
  ('Капитул Дюны', (SELECT id FROM authors WHERE name = 'Фрэнк Герберт'), '9783064457522', 1985, 540, 1),
  ('Пикник на обочине', (SELECT id FROM authors WHERE name = 'Аркадий Стругацкий'), '9783064536715', 1972, 224, 2),
  ('Трудно быть богом', (SELECT id FROM authors WHERE name = 'Аркадий Стругацкий'), '9783064615908', 1964, 256, 3),
  ('Понедельник начинается в субботу', (SELECT id FROM authors WHERE name = 'Аркадий Стругацкий'), '9783064695092', 1965, 320, 2),
  ('Улитка на склоне', (SELECT id FROM authors WHERE name = 'Аркадий Стругацкий'), '9783064774285', 1968, 304, 1),
  ('Обитаемый остров', (SELECT id FROM authors WHERE name = 'Аркадий Стругацкий'), '9783064853478', 1969, 400, 2),
  ('Жук в муравейнике', (SELECT id FROM authors WHERE name = 'Аркадий Стругацкий'), '9783064932661', 1979, 352, 2),
  ('Убийство в «Восточном экспрессе»', (SELECT id FROM authors WHERE name = 'Агата Кристи'), '9783065011853', 1934, 256, 4),
  ('Десять негритят', (SELECT id FROM authors WHERE name = 'Агата Кристи'), '9783065091046', 1939, 272, 3),
  ('Смерть на Ниле', (SELECT id FROM authors WHERE name = 'Агата Кристи'), '9783065170239', 1937, 288, 2),
  ('Убийство Роджера Экройда', (SELECT id FROM authors WHERE name = 'Агата Кристи'), '9783065249423', 1926, 312, 2),
  ('Загадка Эндхауза', (SELECT id FROM authors WHERE name = 'Агата Кристи'), '9783065328616', 1932, 240, 1),
  ('Багдадская встреча', (SELECT id FROM authors WHERE name = 'Агата Кристи'), '9783065407809', 1951, 260, 1),
  ('Солярис', (SELECT id FROM authors WHERE name = 'Станислав Лем'), '9783065486996', 1961, 256, 3),
  ('Эдем', (SELECT id FROM authors WHERE name = 'Станислав Лем'), '9783065566186', 1959, 280, 1),
  ('Непобедимый', (SELECT id FROM authors WHERE name = 'Станислав Лем'), '9783065645379', 1964, 288, 2),
  ('Сумма технологии', (SELECT id FROM authors WHERE name = 'Станислав Лем'), '9783065724562', 1964, 560, 1),
  ('Кибериада', (SELECT id FROM authors WHERE name = 'Станислав Лем'), '9783065803755', 1965, 352, 2),
  ('Фиаско', (SELECT id FROM authors WHERE name = 'Станислав Лем'), '9783065882941', 1986, 448, 1),
  ('Война и мир', (SELECT id FROM authors WHERE name = 'Лев Толстой'), '9783065962131', 1869, 1274, 3),
  ('Анна Каренина', (SELECT id FROM authors WHERE name = 'Лев Толстой'), '9783066041323', 1877, 864, 2),
  ('Воскресение', (SELECT id FROM authors WHERE name = 'Лев Толстой'), '9783066120516', 1899, 512, 1),
  ('Детство', (SELECT id FROM authors WHERE name = 'Лев Толстой'), '9783066199703', 1852, 208, 2),
  ('Хаджи-Мурат', (SELECT id FROM authors WHERE name = 'Лев Толстой'), '9783066278897', 1912, 240, 1),
  ('Исповедь', (SELECT id FROM authors WHERE name = 'Лев Толстой'), '9783066358087', 1882, 128, 2);

INSERT INTO book_genres (book_id, genre_id, is_primary) VALUES
  ((SELECT id FROM books WHERE isbn = '9783064061576'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064140769'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064219953'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064299146'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064299146'), (SELECT id FROM genres WHERE code = 'fiction'), false),
  ((SELECT id FROM books WHERE isbn = '9783064378339'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064457522'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064536715'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064536715'), (SELECT id FROM genres WHERE code = 'fiction'), false),
  ((SELECT id FROM books WHERE isbn = '9783064615908'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064695092'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064695092'), (SELECT id FROM genres WHERE code = 'fiction'), false),
  ((SELECT id FROM books WHERE isbn = '9783064774285'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064853478'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064932661'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783064932661'), (SELECT id FROM genres WHERE code = 'detective'), false),
  ((SELECT id FROM books WHERE isbn = '9783065011853'), (SELECT id FROM genres WHERE code = 'detective'), true),
  ((SELECT id FROM books WHERE isbn = '9783065091046'), (SELECT id FROM genres WHERE code = 'detective'), true),
  ((SELECT id FROM books WHERE isbn = '9783065170239'), (SELECT id FROM genres WHERE code = 'detective'), true),
  ((SELECT id FROM books WHERE isbn = '9783065249423'), (SELECT id FROM genres WHERE code = 'detective'), true),
  ((SELECT id FROM books WHERE isbn = '9783065328616'), (SELECT id FROM genres WHERE code = 'detective'), true),
  ((SELECT id FROM books WHERE isbn = '9783065407809'), (SELECT id FROM genres WHERE code = 'detective'), true),
  ((SELECT id FROM books WHERE isbn = '9783065407809'), (SELECT id FROM genres WHERE code = 'fiction'), false),
  ((SELECT id FROM books WHERE isbn = '9783065486996'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783065486996'), (SELECT id FROM genres WHERE code = 'fiction'), false),
  ((SELECT id FROM books WHERE isbn = '9783065566186'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783065645379'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783065724562'), (SELECT id FROM genres WHERE code = 'science'), true),
  ((SELECT id FROM books WHERE isbn = '9783065724562'), (SELECT id FROM genres WHERE code = 'fiction'), false),
  ((SELECT id FROM books WHERE isbn = '9783065803755'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783065882941'), (SELECT id FROM genres WHERE code = 'science_fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783065962131'), (SELECT id FROM genres WHERE code = 'fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783066041323'), (SELECT id FROM genres WHERE code = 'fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783066120516'), (SELECT id FROM genres WHERE code = 'fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783066199703'), (SELECT id FROM genres WHERE code = 'fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783066278897'), (SELECT id FROM genres WHERE code = 'fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783066358087'), (SELECT id FROM genres WHERE code = 'fiction'), true),
  ((SELECT id FROM books WHERE isbn = '9783066358087'), (SELECT id FROM genres WHERE code = 'science'), false);

INSERT INTO users (email, full_name) VALUES
  ('anna.petrova@example.com', 'Анна Петрова'),
  ('boris.ivanov@example.com', 'Борис Иванов'),
  ('vera.smirnova@example.com', 'Вера Смирнова'),
  ('gleb.kuznetsov@example.com', 'Глеб Кузнецов'),
  ('daria.popova@example.com', 'Дарья Попова'),
  ('egor.sokolov@example.com', 'Егор Соколов'),
  ('zhanna.lebedeva@example.com', 'Жанна Лебедева'),
  ('igor.morozov@example.com', 'Игорь Морозов'),
  ('kira.volkova@example.com', 'Кира Волкова'),
  ('lev.fedorov@example.com', 'Лев Фёдоров');

INSERT INTO profiles (user_id, phone, birth_date, address) VALUES
  ((SELECT id FROM users WHERE email = 'anna.petrova@example.com'), '+79001110001', '1995-04-12', 'Екатеринбург, ул. Ленина, 1'),
  ((SELECT id FROM users WHERE email = 'boris.ivanov@example.com'), '+79001110002', '1988-09-30', 'Москва, ул. Арбат, 5'),
  ((SELECT id FROM users WHERE email = 'vera.smirnova@example.com'), NULL, '2001-01-20', NULL),
  ((SELECT id FROM users WHERE email = 'gleb.kuznetsov@example.com'), '+79001110004', NULL, 'Казань, ул. Баумана, 7'),
  ((SELECT id FROM users WHERE email = 'daria.popova@example.com'), '+79001110005', '1999-06-05', NULL),
  ((SELECT id FROM users WHERE email = 'egor.sokolov@example.com'), NULL, NULL, NULL),
  ((SELECT id FROM users WHERE email = 'zhanna.lebedeva@example.com'), '+79001110007', '1992-12-01', 'Тюмень, ул. Республики, 9'),
  ((SELECT id FROM users WHERE email = 'igor.morozov@example.com'), '+79001110008', '1985-03-17', NULL);  -- у двух последних профиля нет (необязательная часть 1:1)

INSERT INTO loans (book_id, user_id, loaned_at, due_at, returned_at) VALUES
  ((SELECT id FROM books WHERE isbn = '9783064061576'), (SELECT id FROM users WHERE email = 'anna.petrova@example.com'), now() - interval '60 days', now() - interval '46 days', now() - interval '40 days'),
  ((SELECT id FROM books WHERE isbn = '9783064536715'), (SELECT id FROM users WHERE email = 'anna.petrova@example.com'), now() - interval '50 days', now() - interval '29 days', now() - interval '30 days'),
  ((SELECT id FROM books WHERE isbn = '9783065011853'), (SELECT id FROM users WHERE email = 'anna.petrova@example.com'), now() - interval '10 days', now() - interval '-11 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783064061576'), (SELECT id FROM users WHERE email = 'boris.ivanov@example.com'), now() - interval '45 days', now() - interval '15 days', now() - interval '16 days'),
  ((SELECT id FROM books WHERE isbn = '9783065011853'), (SELECT id FROM users WHERE email = 'boris.ivanov@example.com'), now() - interval '40 days', now() - interval '26 days', now() - interval '20 days'),
  ((SELECT id FROM books WHERE isbn = '9783065962131'), (SELECT id FROM users WHERE email = 'boris.ivanov@example.com'), now() - interval '5 days', now() - interval '-16 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783064536715'), (SELECT id FROM users WHERE email = 'vera.smirnova@example.com'), now() - interval '35 days', now() - interval '25 days', now() - interval '26 days'),
  ((SELECT id FROM books WHERE isbn = '9783065486996'), (SELECT id FROM users WHERE email = 'vera.smirnova@example.com'), now() - interval '30 days', now() - interval '16 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783065011853'), (SELECT id FROM users WHERE email = 'gleb.kuznetsov@example.com'), now() - interval '28 days', now() - interval '0 days', now() - interval '1 days'),
  ((SELECT id FROM books WHERE isbn = '9783065091046'), (SELECT id FROM users WHERE email = 'gleb.kuznetsov@example.com'), now() - interval '26 days', now() - interval '12 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783065962131'), (SELECT id FROM users WHERE email = 'daria.popova@example.com'), now() - interval '20 days', now() - interval '13 days', now() - interval '14 days'),
  ((SELECT id FROM books WHERE isbn = '9783064061576'), (SELECT id FROM users WHERE email = 'daria.popova@example.com'), now() - interval '18 days', now() - interval '4 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783064536715'), (SELECT id FROM users WHERE email = 'egor.sokolov@example.com'), now() - interval '15 days', now() - interval '1 days', now() - interval '2 days'),
  ((SELECT id FROM books WHERE isbn = '9783064695092'), (SELECT id FROM users WHERE email = 'egor.sokolov@example.com'), now() - interval '12 days', now() - interval '5 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783065011853'), (SELECT id FROM users WHERE email = 'zhanna.lebedeva@example.com'), now() - interval '70 days', now() - interval '56 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783065486996'), (SELECT id FROM users WHERE email = 'zhanna.lebedeva@example.com'), now() - interval '8 days', now() - interval '3 days', now() - interval '4 days'),
  ((SELECT id FROM books WHERE isbn = '9783065962131'), (SELECT id FROM users WHERE email = 'igor.morozov@example.com'), now() - interval '6 days', now() - interval '-15 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783065091046'), (SELECT id FROM users WHERE email = 'igor.morozov@example.com'), now() - interval '55 days', now() - interval '15 days', now() - interval '16 days'),
  ((SELECT id FROM books WHERE isbn = '9783064061576'), (SELECT id FROM users WHERE email = 'vera.smirnova@example.com'), now() - interval '3 days', now() - interval '-18 days', NULL),
  ((SELECT id FROM books WHERE isbn = '9783064061576'), (SELECT id FROM users WHERE email = 'gleb.kuznetsov@example.com'), now() - interval '2 days', now() - interval '-19 days', NULL);

COMMIT;
