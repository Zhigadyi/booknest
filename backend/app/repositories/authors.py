from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.sorting import SortKey
from app.db.models import Author


class AuthorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, q: str | None, sort: list[SortKey], offset: int, limit: int) -> tuple[list[Author], int]:
        stmt = select(Author)
        if q:
            stmt = stmt.where(Author.name.icontains(q, autoescape=True))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        order = []
        for key in sort:
            column = getattr(Author, key.field)
            order.append(column.desc().nulls_last() if key.descending else column.asc().nulls_last())
        order.append(Author.id.asc())
        return list(self.db.scalars(stmt.order_by(*order).offset(offset).limit(limit))), total

    def get(self, author_id: int) -> Author | None:
        return self.db.get(Author, author_id)

    def add(self, author: Author) -> Author:
        self.db.add(author)
        self.db.flush()
        return author

    def delete(self, author: Author) -> None:
        self.db.delete(author)
        self.db.flush()
