from __future__ import annotations

from typing import TYPE_CHECKING

from app.core.errors import NotFoundError
from app.core.permissions import LIBRARIAN

if TYPE_CHECKING:
    from app.db.models import User
    from app.repositories.users import UserRepository


class UserService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def list(self, offset: int, limit: int) -> tuple[list[User], int]:
        return self.users.list(offset, limit)

    def get_visible(self, user_id: int, actor: User) -> User:
        """Читать чужой профиль может только librarian; для остальных чужой пользователь «не существует» (404)."""
        user = self.users.get(user_id)
        if user is None or (actor.role != LIBRARIAN and actor.id != user.id):
            raise NotFoundError("Пользователь не найден")
        return user
