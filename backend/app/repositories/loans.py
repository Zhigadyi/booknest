from datetime import datetime

from sqlalchemy import exists, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.db.models import Loan


class LoanRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, status: str | None, user_id: int | None, now: datetime, offset: int, limit: int) -> tuple[list[Loan], int]:
        stmt = select(Loan)
        if status == "active":
            stmt = stmt.where(Loan.returned_at.is_(None), Loan.due_at >= now)
        elif status == "overdue":
            stmt = stmt.where(Loan.returned_at.is_(None), Loan.due_at < now)
        elif status == "returned":
            stmt = stmt.where(Loan.returned_at.is_not(None))
        if user_id is not None:
            stmt = stmt.where(Loan.user_id == user_id)
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        page = self.db.scalars(stmt.order_by(Loan.id.desc()).offset(offset).limit(limit))
        return list(page), total

    def get(self, loan_id: int) -> Loan | None:
        return self.db.get(Loan, loan_id)

    def count_active(self, book_id: int) -> int:
        stmt = select(func.count()).select_from(Loan).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
        return self.db.scalar(stmt) or 0

    def user_holds(self, user_id: int, book_id: int) -> bool:
        stmt = select(exists().where(Loan.user_id == user_id, Loan.book_id == book_id, Loan.returned_at.is_(None)))
        return bool(self.db.scalar(stmt))

    def add(self, loan: Loan) -> Loan:
        self.db.add(loan)
        try:
            self.db.flush()
        except IntegrityError as exc:  # второй рубеж защиты: частичный уникальный индекс
            self.db.rollback()
            raise ConflictError("Эта книга уже выдана этому читателю") from exc
        return loan
