"""Регистрация, вход, обновление токена, получение пользователя по токену."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from app.core.errors import ConflictError, UnauthorizedError
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.db.models import User

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from app.core.ratelimit import FailureLimiter
    from app.repositories.users import UserRepository

INVALID_CREDENTIALS = "Неверный e-mail или пароль"  # одно сообщение на любую неудачу: нет пользователя / пароль / аккаунт отключён
_DUMMY_PASSWORD = "dummy-password-for-timing-1"


class AuthService:
    def __init__(
        self,
        users: UserRepository,
        db: Session,
        secret: str,
        access_minutes: int,
        refresh_days: int,
        limiter: FailureLimiter,
        ip_limiter: FailureLimiter,
    ) -> None:
        self.users, self.db, self.secret, self.limiter, self.ip_limiter = users, db, secret, limiter, ip_limiter
        self.access_lifetime = timedelta(minutes=access_minutes)
        self.refresh_lifetime = timedelta(days=refresh_days)
        self._dummy_hash: str | None = None

    def register(self, email: str, full_name: str, password: str) -> User:
        if self.users.email_taken(email):
            raise ConflictError("Пользователь с таким e-mail уже существует")
        user = self.users.add(User(email=email, full_name=full_name, password_hash=hash_password(password), role="member"))
        self.db.commit()
        return user

    def _check_password(self, user: User | None, password: str) -> bool:
        """Для несуществующего пользователя тоже считается bcrypt: время ответа не выдаёт, есть ли такой e-mail."""
        if user is None:
            self._dummy_hash = self._dummy_hash or hash_password(_DUMMY_PASSWORD)
            verify_password(password, self._dummy_hash)
            return False
        return verify_password(password, user.password_hash) and user.is_active

    def login(self, email: str, password: str, client_ip: str) -> tuple[str, str]:
        """Два ограничителя: по паре «IP + e-mail» (подбор пароля к одному аккаунту) и по одному IP с большим порогом
        (перебор многих аккаунтов с одного адреса: смена e-mail счётчик пары не накручивает)."""
        pair_key = f"{client_ip}|{email.lower()}"
        self.limiter.ensure_allowed(pair_key)
        self.ip_limiter.ensure_allowed(client_ip)
        user = self.users.get_by_email(email)
        if not self._check_password(user, password) or user is None:
            self.limiter.register_failure(pair_key)
            self.ip_limiter.register_failure(client_ip)
            raise UnauthorizedError(INVALID_CREDENTIALS)
        self.limiter.reset(pair_key)
        return self._access(user), create_token(user.id, user.role, "refresh", self.secret, self.refresh_lifetime)

    def _access(self, user: User) -> str:
        return create_token(user.id, user.role, "access", self.secret, self.access_lifetime)

    def refresh(self, refresh_token: str) -> str:
        payload = decode_token(refresh_token, self.secret, "refresh")
        user = self.users.get(payload.user_id)
        if user is None or not user.is_active:  # пользователя удалили или отключили после выдачи токена
            raise UnauthorizedError("Недействительный или просроченный токен")
        return self._access(user)

    def user_from_access_token(self, token: str) -> User:
        """Права берутся из БД, а не из claim role в токене: понижение или блокировка действуют сразу, без ожидания exp."""
        payload = decode_token(token, self.secret, "access")
        user = self.users.get(payload.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("Недействительный или просроченный токен")
        return user
