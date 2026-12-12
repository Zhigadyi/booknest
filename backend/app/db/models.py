"""Модели SQLAlchemy 2.0. Один-в-один с db/schema.sql (миграция 0001): имена таблиц, столбцов, ключей и ограничений.
Схему создают только миграции Alembic: приложение не создаёт таблицы само."""

from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
    select,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, column_property, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"
    __table_args__ = (
        CheckConstraint("char_length(name) BETWEEN 2 AND 120", name="authors_name_len"),
        CheckConstraint("birth_year BETWEEN 1 AND 2100", name="authors_birth_year_rg"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    birth_year: Mapped[int | None] = mapped_column(SmallInteger)
    country: Mapped[str | None] = mapped_column(Text)
    bio: Mapped[str] = mapped_column(Text, server_default="")


class Genre(Base):
    __tablename__ = "genres"
    __table_args__ = (
        UniqueConstraint("code", name="genres_code_key"),
        UniqueConstraint("name", name="genres_name_key"),
        CheckConstraint("code ~ '^[a-z_]+$'", name="genres_code_fmt"),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(Text)
    name: Mapped[str] = mapped_column(Text)


class BookGenre(Base):
    """Связка M:N с составным первичным ключом. is_primary — основной жанр, его отдаёт API в поле genre."""

    __tablename__ = "book_genres"
    __table_args__ = (
        Index("book_genres_one_primary", "book_id", unique=True, postgresql_where=text("is_primary")),
        Index("book_genres_genre_idx", "genre_id"),
    )

    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE", name="book_genres_book_fk"), primary_key=True)
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.id", ondelete="RESTRICT", name="book_genres_genre_fk"), primary_key=True)
    is_primary: Mapped[bool] = mapped_column(server_default=text("false"))

    genre: Mapped[Genre] = relationship()


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        UniqueConstraint("isbn", name="books_isbn_key"),
        CheckConstraint("isbn ~ '^[0-9]{13}$'", name="books_isbn_digits"),
        CheckConstraint("char_length(title) BETWEEN 1 AND 200", name="books_title_len"),
        CheckConstraint("year BETWEEN 1450 AND 2100", name="books_year_rg"),
        CheckConstraint("pages BETWEEN 1 AND 10000", name="books_pages_rg"),
        CheckConstraint("copies_total BETWEEN 1 AND 1000", name="books_copies_rg"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="RESTRICT", name="books_author_fk"))
    isbn: Mapped[str] = mapped_column(String(13))
    year: Mapped[int] = mapped_column(SmallInteger)
    pages: Mapped[int] = mapped_column(SmallInteger)
    copies_total: Mapped[int] = mapped_column(SmallInteger)
    description: Mapped[str] = mapped_column(Text, server_default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    author: Mapped[Author] = relationship()
    genre_links: Mapped[list[BookGenre]] = relationship(
        cascade="all, delete-orphan", passive_deletes=True, order_by="BookGenre.is_primary.desc()"
    )

    @property
    def genre(self) -> str:
        """Код основного жанра (поле genre контракта API)."""
        return next(link.genre.code for link in self.genre_links if link.is_primary)

    @property
    def genres(self) -> list[str]:
        return [link.genre.code for link in self.genre_links]

    @property
    def copies_available(self) -> int:
        """Не хранится в БД: всего экземпляров минус активные выдачи (3NF)."""
        return self.copies_total - self.on_hand  # type: ignore[attr-defined]


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(r"email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'", name="users_email_fmt"),
        CheckConstraint("char_length(full_name) BETWEEN 2 AND 120", name="users_name_len"),
        CheckConstraint("role IN ('member', 'librarian')", name="users_role_chk"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(Text)
    password_hash: Mapped[str] = mapped_column(Text, server_default="!")  # bcrypt; наружу не отдаётся ни одной схемой
    role: Mapped[str] = mapped_column(Text, server_default="member")
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    profile: Mapped["Profile | None"] = relationship(back_populates="user", uselist=False)


class Profile(Base):
    """1:1 с users: первичный ключ профиля — одновременно внешний ключ."""

    __tablename__ = "profiles"
    __table_args__ = (
        CheckConstraint(r"phone IS NULL OR phone ~ '^\+?[0-9]{10,15}$'", name="profiles_phone_fmt"),
        CheckConstraint("birth_date IS NULL OR birth_date < CURRENT_DATE", name="profiles_birth_past"),
    )

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE", name="profiles_user_fk"), primary_key=True)
    phone: Mapped[str | None] = mapped_column(Text)
    birth_date: Mapped[date | None] = mapped_column(Date)
    address: Mapped[str | None] = mapped_column(Text)

    user: Mapped[User] = relationship(back_populates="profile")


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        CheckConstraint("due_at > loaned_at", name="loans_due_after"),
        CheckConstraint("returned_at IS NULL OR returned_at >= loaned_at", name="loans_return_after"),
        Index("loans_one_active_per_user_book", "user_id", "book_id", unique=True, postgresql_where=text("returned_at IS NULL")),
        Index("loans_active_due_idx", "due_at", postgresql_where=text("returned_at IS NULL")),
        Index("loans_book_id_idx", "book_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="RESTRICT", name="loans_book_fk"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT", name="loans_user_fk"))
    loaned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    @property
    def status(self) -> str:
        """active | overdue | returned — вычисляется, не хранится."""
        if self.returned_at is not None:
            return "returned"
        return "overdue" if self.due_at < datetime.now(self.due_at.tzinfo) else "active"


# Число книг «на руках» — коррелированный подзапрос, считается в БД вместе с выборкой книги
Book.on_hand = column_property(  # type: ignore[attr-defined]
    select(func.count(Loan.id)).where(Loan.book_id == Book.id, Loan.returned_at.is_(None)).correlate_except(Loan).scalar_subquery()
)

# e-mail уникален без учёта регистра (функциональный индекс)
Index("users_email_lower_key", func.lower(User.email), unique=True)
