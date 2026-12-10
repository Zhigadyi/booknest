from __future__ import annotations

from typing import TYPE_CHECKING, Any

from app.core.errors import ConflictError, NotFoundError
from app.db.models import User

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from app.repositories.users import UserRepository


class UserService:
    def __init__(self, users: UserRepository, db: Session) -> None:
        self.users, self.db = users, db

    def list(self, offset: int, limit: int) -> tuple[list[User], int]:
        return self.users.list(offset, limit)

    def get(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundError("Пользователь не найден")
        return user

    def create(self, data: dict[str, Any]) -> User:
        if self.users.email_taken(data["email"]):
            raise ConflictError("Пользователь с таким e-mail уже существует")
        user = self.users.add(User(**data))
        self.db.commit()
        return user
