"""Выдача и возврат книг. Выдача — одна транзакция: блокировка строки книги → проверки → вставка → commit.
Блокировка (SELECT … FOR UPDATE) не даёт двум параллельным запросам выдать «последний экземпляр» обоим."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from app.core.errors import ConflictError, ForbiddenError, NotFoundError, UnprocessableError
from app.core.permissions import LIBRARIAN
from app.db.models import Loan

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy.orm import Session

    from app.db.models import User
    from app.repositories.books import BookRepository
    from app.repositories.loans import LoanRepository
    from app.repositories.users import UserRepository


def utc_now() -> datetime:
    return datetime.now(UTC)


class LoanService:
    def __init__(
        self,
        loans: LoanRepository,
        books: BookRepository,
        users: UserRepository,
        db: Session,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self.loans, self.books, self.users, self.db, self.clock = loans, books, users, db, clock

    def search(self, status: str | None, user_id: int | None, offset: int, limit: int) -> tuple[list[Loan], int]:
        return self.loans.list(status, user_id, self.clock(), offset, limit)

    def get(self, loan_id: int) -> Loan:
        loan = self.loans.get(loan_id)
        if loan is None:
            raise NotFoundError("Выдача не найдена")
        return loan

    def list_for(self, actor: User, status: str | None, user_id: int | None, offset: int, limit: int) -> tuple[list[Loan], int]:
        """member видит только свои выдачи (параметр user_id для него игнорируется), librarian — любые."""
        scope = user_id if actor.role == LIBRARIAN else actor.id
        return self.search(status, scope, offset, limit)

    def get_visible(self, loan_id: int, actor: User) -> Loan:
        loan = self.get(loan_id)
        if actor.role != LIBRARIAN and loan.user_id != actor.id:
            raise NotFoundError("Выдача не найдена")  # 404, а не 403: не подтверждаем, что чужая выдача существует
        return loan

    def issue_for(self, actor: User, requested_user_id: int | None, book_id: int, days: int) -> Loan:
        """member берёт книгу только себе; librarian оформляет выдачу указанному читателю."""
        if actor.role == LIBRARIAN:
            if requested_user_id is None:
                raise UnprocessableError("Укажите читателя", ("body", "userId"))
            return self.issue(requested_user_id, book_id, days)
        if requested_user_id is not None and requested_user_id != actor.id:
            raise ForbiddenError("Читатель может брать книги только себе")
        return self.issue(actor.id, book_id, days)

    def give_back_for(self, actor: User, loan_id: int) -> Loan:
        self.get_visible(loan_id, actor)
        return self.give_back(loan_id)

    def issue(self, user_id: int, book_id: int, days: int) -> Loan:
        if self.users.get(user_id) is None:
            raise NotFoundError("Пользователь не найден")
        book = self.books.lock(book_id)  # дальше и до commit строка книги заблокирована для других выдач
        if book is None:
            raise NotFoundError("Книга не найдена")
        if self.loans.user_holds(user_id, book_id):
            raise ConflictError("Эта книга уже выдана этому читателю")
        if self.loans.count_active(book_id) >= book.copies_total:
            raise ConflictError("Свободных экземпляров нет")
        now = self.clock()
        loan = self.loans.add(Loan(book_id=book_id, user_id=user_id, loaned_at=now, due_at=now + timedelta(days=days)))
        self.db.commit()
        return loan

    def give_back(self, loan_id: int) -> Loan:
        loan = self.get(loan_id)
        if loan.returned_at is not None:
            raise ConflictError("Книга уже возвращена")
        loan.returned_at = max(self.clock(), loan.loaned_at)
        self.db.commit()
        return loan
