from sqlalchemy import exists, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.db.models import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, offset: int, limit: int) -> tuple[list[User], int]:
        total = self.db.scalar(select(func.count()).select_from(User)) or 0
        stmt = select(User).order_by(User.id).offset(offset).limit(limit)
        return list(self.db.scalars(stmt)), total

    def get(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(func.lower(User.email) == email.lower()))

    def email_taken(self, email: str) -> bool:
        return bool(self.db.scalar(select(exists().where(func.lower(User.email) == email.lower()))))

    def add(self, user: User) -> User:
        self.db.add(user)
        try:
            self.db.flush()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Пользователь с таким e-mail уже существует") from exc
        return user
