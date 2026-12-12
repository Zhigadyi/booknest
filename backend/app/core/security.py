"""Пароли (bcrypt через passlib) и токены (JWT, HS256). Модуль не знает ни про БД, ни про FastAPI."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

import jwt
from passlib.context import CryptContext

from app.core.errors import UnauthorizedError

ALGORITHM = "HS256"  # алгоритм фиксирован и при разборе передаётся явным списком: подмена на «none» невозможна
TokenType = Literal["access", "refresh"]

_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return _pwd.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Заблокированный аккаунт ('!') и любой неопознаваемый хеш дают False, а не исключение."""
    try:
        return bool(_pwd.verify(password, password_hash))
    except ValueError:
        return False


@dataclass(frozen=True)
class TokenPayload:
    user_id: int
    role: str
    type: TokenType


def create_token(user_id: int, role: str, kind: TokenType, secret: str, lifetime: timedelta, now: datetime | None = None) -> str:
    """В payload только sub, role, exp, iat, type — ни e-mail, ни имени, ни телефона: токен читается любым (он лишь подписан)."""
    issued = now or datetime.now(UTC)
    claims = {"sub": str(user_id), "role": role, "iat": issued, "exp": issued + lifetime, "type": kind}
    return jwt.encode(claims, secret, algorithm=ALGORITHM)


def decode_token(token: str, secret: str, expected: TokenType) -> TokenPayload:
    """Проверяет подпись, срок действия, наличие обязательных полей и тип токена (refresh не годится как access)."""
    try:
        claims = jwt.decode(token, secret, algorithms=[ALGORITHM], options={"require": ["sub", "exp", "iat", "type"]})
        user_id = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:  # причину наружу не отдаём
        raise UnauthorizedError("Недействительный или просроченный токен") from exc
    if claims.get("type") != expected:
        raise UnauthorizedError("Недействительный или просроченный токен")
    return TokenPayload(user_id=user_id, role=str(claims.get("role", "")), type=expected)
