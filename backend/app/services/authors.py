from __future__ import annotations

from typing import TYPE_CHECKING, Any

from app.core.errors import ConflictError, NotFoundError
from app.db.models import Author

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from app.core.sorting import SortKey
    from app.repositories.authors import AuthorRepository
    from app.repositories.books import BookRepository


class AuthorService:
    def __init__(self, authors: AuthorRepository, books: BookRepository, db: Session) -> None:
        self.authors, self.books, self.db = authors, books, db

    def list(self, q: str | None, sort: list[SortKey], offset: int, limit: int) -> tuple[list[Author], int]:
        return self.authors.list(q, sort, offset, limit)

    def get(self, author_id: int) -> Author:
        author = self.authors.get(author_id)
        if author is None:
            raise NotFoundError("Автор не найден")
        return author

    def create(self, data: dict[str, Any]) -> Author:
        author = self.authors.add(Author(**data))
        self.db.commit()
        return author

    def update(self, author_id: int, changes: dict[str, Any]) -> Author:
        author = self.get(author_id)
        for name, value in changes.items():
            setattr(author, name, value)
        self.db.commit()
        return author

    def delete(self, author_id: int) -> None:
        author = self.get(author_id)
        if self.books.exists_for_author(author_id):
            raise ConflictError("Нельзя удалить автора, у которого есть книги")
        self.authors.delete(author)
        self.db.commit()
