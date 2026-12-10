"""Начальная схема: 7 таблиц части A (ЛР 8).

Revision ID: 0001
Revises:
Применённую ревизию не редактируют: изменения схемы — только новыми ревизиями.
"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

UPGRADE_SQL = r"""
CREATE TABLE authors (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        text    NOT NULL,
    birth_year  smallint,
    country     text,
    bio         text    NOT NULL DEFAULT '',
    CONSTRAINT authors_name_len      CHECK (char_length(name) BETWEEN 2 AND 120),
    CONSTRAINT authors_birth_year_rg CHECK (birth_year BETWEEN 1 AND 2100)
);

CREATE TABLE genres (
    id    smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code  text NOT NULL,                     -- машинное имя, совпадает с жанрами API (science_fiction)
    name  text NOT NULL,                     -- название для людей
    CONSTRAINT genres_code_key UNIQUE (code),
    CONSTRAINT genres_name_key UNIQUE (name),
    CONSTRAINT genres_code_fmt CHECK (code ~ '^[a-z_]+$')
);

CREATE TABLE books (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title         text        NOT NULL,
    author_id     integer     NOT NULL,
    isbn          char(13)    NOT NULL,
    year          smallint    NOT NULL,
    pages         smallint    NOT NULL,
    copies_total  smallint    NOT NULL,
    description   text        NOT NULL DEFAULT '',
    created_at    timestamptz NOT NULL DEFAULT now(),
    -- RESTRICT: автора с книгами удалить нельзя (в API это 409), каскад молча уничтожил бы каталог
    CONSTRAINT books_author_fk     FOREIGN KEY (author_id) REFERENCES authors (id) ON DELETE RESTRICT,
    CONSTRAINT books_isbn_key      UNIQUE (isbn),
    CONSTRAINT books_isbn_digits   CHECK (isbn ~ '^[0-9]{13}$'),
    CONSTRAINT books_title_len     CHECK (char_length(title) BETWEEN 1 AND 200),
    CONSTRAINT books_year_rg       CHECK (year BETWEEN 1450 AND 2100),
    CONSTRAINT books_pages_rg      CHECK (pages BETWEEN 1 AND 10000),
    CONSTRAINT books_copies_rg     CHECK (copies_total BETWEEN 1 AND 1000)
);

-- M:N книги <-> жанры; составной первичный ключ не допускает дубль пары
CREATE TABLE book_genres (
    book_id     integer  NOT NULL,
    genre_id    smallint NOT NULL,
    is_primary  boolean  NOT NULL DEFAULT false,   -- основной жанр: его отдаёт API в поле genre
    PRIMARY KEY (book_id, genre_id),
    -- CASCADE: строка-связка бессмысленна без книги
    CONSTRAINT book_genres_book_fk  FOREIGN KEY (book_id)  REFERENCES books (id)  ON DELETE CASCADE,
    -- RESTRICT: жанр, на который ссылаются книги, удалять нельзя
    CONSTRAINT book_genres_genre_fk FOREIGN KEY (genre_id) REFERENCES genres (id) ON DELETE RESTRICT
);
-- у книги не более одного основного жанра
CREATE UNIQUE INDEX book_genres_one_primary ON book_genres (book_id) WHERE is_primary;
-- поиск книг по жанру (первичный ключ начинается с book_id и здесь не помогает)
CREATE INDEX book_genres_genre_idx ON book_genres (genre_id);

CREATE TABLE users (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email       text        NOT NULL,
    full_name   text        NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT users_email_fmt CHECK (email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
    CONSTRAINT users_name_len  CHECK (char_length(full_name) BETWEEN 2 AND 120)
);
-- e-mail уникален без учёта регистра
CREATE UNIQUE INDEX users_email_lower_key ON users (lower(email));

-- 1:1 с users: первичный ключ профиля одновременно внешний ключ
CREATE TABLE profiles (
    user_id     integer PRIMARY KEY,
    phone       text,
    birth_date  date,
    address     text,
    -- CASCADE: профиль — часть пользователя и не живёт отдельно
    CONSTRAINT profiles_user_fk    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT profiles_phone_fmt  CHECK (phone IS NULL OR phone ~ '^\+?[0-9]{10,15}$'),
    CONSTRAINT profiles_birth_past CHECK (birth_date IS NULL OR birth_date < CURRENT_DATE)
);

CREATE TABLE loans (
    id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_id      integer     NOT NULL,
    user_id      integer     NOT NULL,
    loaned_at    timestamptz NOT NULL DEFAULT now(),
    due_at       timestamptz NOT NULL,
    returned_at  timestamptz,                       -- NULL = книга на руках
    -- RESTRICT у обоих ключей: история выдач — учётные данные, её нельзя стереть удалением книги или читателя
    CONSTRAINT loans_book_fk      FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE RESTRICT,
    CONSTRAINT loans_user_fk      FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT,
    CONSTRAINT loans_due_after    CHECK (due_at > loaned_at),
    CONSTRAINT loans_return_after CHECK (returned_at IS NULL OR returned_at >= loaned_at)
);
-- один читатель не может держать две одинаковые книги одновременно
CREATE UNIQUE INDEX loans_one_active_per_user_book ON loans (user_id, book_id) WHERE returned_at IS NULL;
"""

DROP_ORDER = ("loans", "profiles", "users", "book_genres", "books", "genres", "authors")


def upgrade() -> None:
    op.execute(UPGRADE_SQL)


def downgrade() -> None:
    for table in DROP_ORDER:  # от зависимых таблиц к базовым
        op.execute(f"DROP TABLE {table}")
