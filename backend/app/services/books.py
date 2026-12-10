"""Правила предметной области для книг. SQL здесь нет — только вызовы репозиториев; транзакцию фиксирует сервис."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from app.core.errors import ConflictError, NotFoundError, UnprocessableError
from app.core.sorting import SortKey
from app.db.models import Book, BookGenre

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from app.db.models import Genre
    from app.repositories.authors import AuthorRepository
    from app.repositories.books import BookRepository
    from app.repositories.genres import GenreRepository


class BookService:
    def __init__(self, books: BookRepository, authors: AuthorRepository, genres: GenreRepository, db: Session) -> None:
        self.books, self.authors, self.genres, self.db = books, authors, genres, db

    def search(
        self, q: str | None, genre: str | None, available_only: bool, sort: list[SortKey], offset: int, limit: int
    ) -> tuple[list[Book], int]:
        return self.books.list(q, genre, available_only, None, sort, offset, limit)

    def list_of_author(self, author_id: int, sort: list[SortKey], offset: int, limit: int) -> tuple[list[Book], int]:
        if self.authors.get(author_id) is None:
            raise NotFoundError("Автор не найден")
        return self.books.list(None, None, False, author_id, sort, offset, limit)

    def get(self, book_id: int) -> Book:
        book = self.books.get(book_id)
        if book is None:
            raise NotFoundError("Книга не найдена")
        return book

    def _require_author(self, author_id: int) -> None:
        if self.authors.get(author_id) is None:
            raise UnprocessableError("Автор с таким id не существует", ("body", "authorId"))

    def _require_genre(self, code: str) -> Genre:
        genre = self.genres.get_by_code(code)
        if genre is None:
            raise UnprocessableError("Такого жанра нет в справочнике", ("body", "genre"))
        return genre

    def _require_isbn_free(self, isbn: str, own_id: int | None = None) -> None:
        if self.books.isbn_taken(isbn, own_id):
            raise ConflictError("Книга с таким ISBN уже существует")

    def create(self, data: dict[str, Any]) -> Book:
        fields = dict(data)
        genre = self._require_genre(fields.pop("genre"))
        self._require_author(fields["author_id"])
        self._require_isbn_free(fields["isbn"])
        book = Book(**fields)
        book.genre_links = [BookGenre(genre=genre, is_primary=True)]
        self.books.add(book)
        self.db.commit()
        return self.get(book.id)

    def update(self, book_id: int, changes: dict[str, Any]) -> Book:
        book = self.get(book_id)
        fields = dict(changes)
        new_genre = self._require_genre(fields.pop("genre")) if "genre" in fields else None
        if "author_id" in fields:
            self._require_author(fields["author_id"])
        if "isbn" in fields:
            self._require_isbn_free(fields["isbn"], own_id=book_id)
        if "copies_total" in fields and fields["copies_total"] < book.on_hand:  # type: ignore[attr-defined]
            raise UnprocessableError("Экземпляров не может быть меньше, чем выдано сейчас", ("body", "copiesTotal"))
        for name, value in fields.items():
            setattr(book, name, value)
        if new_genre is not None:
            self._set_primary_genre(book, new_genre)
        self.books.flush()
        self.db.commit()
        return self.get(book_id)

    def _set_primary_genre(self, book: Book, genre: Genre) -> None:
        old = next((link for link in book.genre_links if link.is_primary), None)
        if old is not None and old.genre_id == genre.id:
            return
        if old is not None:
            old.is_primary = False
            self.books.flush()  # частичный уникальный индекс: двух основных жанров одновременно быть не может
        existing = next((link for link in book.genre_links if link.genre_id == genre.id), None)
        if existing is not None:
            existing.is_primary = True
        else:
            book.genre_links.append(BookGenre(genre=genre, is_primary=True))

    def delete(self, book_id: int) -> None:
        book = self.get(book_id)
        if self.books.has_loans(book_id):
            raise ConflictError("Нельзя удалить книгу, по которой есть история выдач")
        self.books.delete(book)
        self.db.commit()
