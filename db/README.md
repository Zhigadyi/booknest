# База данных BookNest

PostgreSQL 16. Часть A (ЛР 8): схема и данные на чистом SQL; ORM и миграции — часть B.

## ER-диаграмма
![ER](er.png)
Источник — `er.mmd` (Mermaid).

## Таблицы
| Таблица | Назначение | Ключевые ограничения |
|---|---|---|
| `authors` | авторы | CHECK длины имени, года рождения |
| `genres` | справочник жанров | UNIQUE `code` и `name`, CHECK формата кода |
| `books` | книги | FK автор (RESTRICT), UNIQUE `isbn`, CHECK: ISBN из 13 цифр, год 1450–2100, страницы, экземпляры |
| `book_genres` | связь M:N книги–жанры | PK (book_id, genre_id); частичный UNIQUE — один основной жанр на книгу |
| `users` | читатели | UNIQUE `lower(email)`, CHECK формата e-mail |
| `profiles` | 1:1 с users | PK = FK `user_id`; CHECK телефона и даты рождения |
| `loans` | выдачи | FK книга/читатель (RESTRICT), CHECK `due_at > loaned_at`, `returned_at >= loaned_at`, частичный UNIQUE «одна активная выдача на пару» |

Типы связей: **1:N** authors→books, users→loans, books→loans; **M:N** books↔genres через `book_genres`; **1:1** users↔profiles.

## Нормализация (3NF)
- Жанры — отдельная таблица и связь M:N, а не строка «a, b, c».
- Число доступных экземпляров **не хранится**: это `copies_total` минус активные выдачи (`returned_at IS NULL`). Хранимый счётчик дублировал бы данные `loans` и мог бы разойтись с ними.
- Персональные данные читателя вынесены в `profiles` и необязательны.
- Название страны оставлено текстом в `authors.country`: в ЛР это атрибут автора, а не сущность; при росте требований выносится в справочник.

## Выбор ON DELETE
| Связь | Поведение | Почему |
|---|---|---|
| books.author_id → authors | RESTRICT | нельзя случайно удалить автора вместе с каталогом; в API — 409 |
| book_genres.book_id → books | CASCADE | строка-связка не имеет смысла без книги |
| book_genres.genre_id → genres | RESTRICT | нельзя удалить жанр, на который ссылаются книги |
| profiles.user_id → users | CASCADE | профиль — часть пользователя |
| loans.book_id / user_id | RESTRICT | история выдач — учётные данные; её не стирает удаление книги или читателя |

## Файлы и порядок запуска
```
export PGHOST=localhost PGUSER=postgres          # свои параметры
db/reset.sh                    # удалить БД → создать → schema.sql → seed.sql
psql -d booknest -f db/queries.sql          # 12 запросов
psql -d booknest -f db/constraint_checks.sql   # заведомо неверные операции (должны падать)
# замеры индексов — в отдельной базе, чтобы не засорять учебную:
createdb bench && psql -d bench -f db/schema.sql -f db/bench_data.sql
psql -d bench -f db/indexes.sql
```
Результаты: `docs/lab8a/constraint-errors.txt` (тексты ошибок), `docs/lab8a/explain.txt` (планы до/после).

## Индексы
| Индекс | Зачем | Было → стало |
|---|---|---|
| `loans_active_due_idx (due_at) WHERE returned_at IS NULL` | просроченные выдачи: читаются только книги «на руках» (3% таблицы), порядок по сроку готов | 9,7 мс (Bitmap Scan + сортировка 9 000 строк) → 0,15 мс (Index Scan, остановка после 20 строк) |
| `loans_book_id_idx (book_id)` | FK без индекса: история выдач книги и проверка RESTRICT при удалении книги | 17,1 мс (Parallel Seq Scan) → 0,19 мс (Bitmap Index Scan) |

Замечание: запрос «сколько экземпляров на руках» уже обслуживается частичным уникальным индексом `loans_one_active_per_user_book` (в плане он используется), а новый индекс ему почти не нужен.
