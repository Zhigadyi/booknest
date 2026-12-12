"""ТЕСТОВЫЙ ДВОЙНИК passlib.context.CryptContext (только когда passlib/bcrypt нет в среде).
Это НЕ bcrypt: хеш — scrypt с солью в формате «$2b$test$…», чтобы проверять логику вокруг хеширования:
соль случайна, пароль не хранится открытым, неопознаваемый хеш ('!') даёт ValueError, как в passlib."""

import hashlib
import os


class CryptContext:
    def __init__(self, schemes: list[str], deprecated: str = "auto") -> None:
        assert schemes == ["bcrypt"]

    def hash(self, secret: str) -> str:
        salt = os.urandom(8).hex()
        return f"$2b$test${salt}${hashlib.scrypt(secret.encode(), salt=salt.encode(), n=2**10, r=8, p=1).hex()}"

    def verify(self, secret: str, hashed: str) -> bool:
        if not hashed.startswith("$2b$test$"):
            raise ValueError("hash could not be identified")
        _, _, _, salt, digest = hashed.split("$")
        return hashlib.scrypt(secret.encode(), salt=salt.encode(), n=2**10, r=8, p=1).hex() == digest
