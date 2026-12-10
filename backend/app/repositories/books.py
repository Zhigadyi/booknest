"""SQL-запросы к книгам. Фильтрация, сортировка и пагинация — в БД; связи грузятся жадно (selectinload) — без N+1."""

from sqlalchemy import Select, exists, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ConflictError
from app.core.sorting import SortKey
from app.db.models import Author, Book, BookGenre, Genre, Loan

_EAGER = (selectinload(Book.author), selectinload(Book.genre_links).selectinload(BookGenre.genre))


class BookRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _filtered(self, q: str | None, genre: str | None, available_only: bool, author_id: int | None) -> Select[tuple[Book]]:
        stmt = select(Book)
        if q:
            stmt = stmt.where(
                Book.title.icontains(q, autoescape=True)
                | exists().where(Author.id == Book.author_id, Author.name.icontains(q, autoescape=True))
            )
        if genre:
            stmt = stmt.where(exists().where(BookGenre.book_id == Book.id, BookGenre.genre_id == Genre.id, Genre.code == genre))
        if available_only:
            stmt = stmt.where(Book.copies_total - Book.on_hand > 0)  # type: ignore[attr-defined]
        if author_id is not None:
            stmt = stmt.where(Book.author_id == author_id)
        return stmt

    def list(
        self,
        q: str | None,
        genre: str | None,
        available_only: bool,
        author_id: int | None,
        sort: list[SortKey],
        offset: int,
        limit: int,
    ) -> tuple[list[Book], int]:
        filtered = self._filtered(q, genre, available_only, author_id)
        total = self.db.scalar(select(func.count()).select_from(filtered.order_by(None).subquery())) or 0
        order = [(getattr(Book, k.field).desc() if k.descending else getattr(Book, k.field).asc()) for k in sort]
        order.append(Book.id.asc())  # стабильный порядок: без ORDER BY страницы «плывут»
        stmt = filtered.order_by(*order).offset(offset).limit(limit).options(*_EAGER)
        return list(self.db.scalars(stmt)), total

    def get(self, book_id: int) -> Book | None:
        return self.db.scalar(select(Book).where(Book.id == book_id).options(*_EAGER))

    def lock(self, book_id: int) -> Book | None:
        """SELECT … FOR UPDATE: параллельные выдачи одной книги встают в очередь на этой строке."""
        stmt = select(Book).where(Book.id == book_id).with_for_update().options(*_EAGER)
        return self.db.scalar(stmt.execution_options(populate_existing=True))

    def isbn_taken(self, isbn: str, exclude_id: int | None = None) -> bool:
        stmt = select(exists().where(Book.isbn == isbn, Book.id != (exclude_id or 0)))
        return bool(self.db.scalar(stmt))

    def add(self, book: Book) -> Book:
        self.db.add(book)
        try:
            self.db.flush()
        except IntegrityError as exc:  # гонка: проверка isbn_taken прошла, а соседний запрос успел вставить
            self.db.rollback()
            raise ConflictError("Книга с таким ISBN уже существует") from exc
        return book

    def flush(self) -> None:
        try:
            self.db.flush()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Книга с таким ISBN уже существует") from exc

    def has_loans(self, book_id: int) -> bool:
        return bool(self.db.scalar(select(exists().where(Loan.book_id == book_id))))

    def delete(self, book: Book) -> None:
        self.db.delete(book)
        self.db.flush()

    def exists_for_author(self, author_id: int) -> bool:
        return bool(self.db.scalar(select(exists().where(Book.author_id == author_id))))
