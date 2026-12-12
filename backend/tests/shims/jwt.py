"""ТЕСТОВЫЙ ДВОЙНИК PyJWT (только когда настоящего пакета нет в среде): HS256 на стандартной библиотеке.
Повторяет ту часть API, которую использует app/core/security.py: encode, decode(algorithms=, options={"require"}),
исключения, автоматическая проверка exp. Это моё понимание поведения PyJWT, а не сам PyJWT."""

import base64
import hashlib
import hmac
import json
from datetime import datetime
from time import time
from typing import Any


class InvalidTokenError(Exception):
    pass


class ExpiredSignatureError(InvalidTokenError):
    pass


class DecodeError(InvalidTokenError):
    pass


class InvalidSignatureError(DecodeError):
    pass


class MissingRequiredClaimError(InvalidTokenError):
    pass


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _num(value: Any) -> Any:
    return int(value.timestamp()) if isinstance(value, datetime) else value


def encode(payload: dict[str, Any], key: str, algorithm: str = "HS256") -> str:
    assert algorithm == "HS256"
    header = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    body = _b64(json.dumps({k: _num(v) for k, v in payload.items()}, separators=(",", ":")).encode())
    signature = hmac.new(key.encode(), f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{_b64(signature)}"


def decode(token: str, key: str, algorithms: list[str], options: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        header_b64, body_b64, sig_b64 = token.split(".")
        header = json.loads(_unb64(header_b64))
        claims = json.loads(_unb64(body_b64))
    except Exception as exc:
        raise DecodeError("Not enough segments") from exc
    if header.get("alg") not in algorithms:
        raise InvalidTokenError("The specified alg value is not allowed")
    expected = hmac.new(key.encode(), f"{header_b64}.{body_b64}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, _unb64(sig_b64)):
        raise InvalidSignatureError("Signature verification failed")
    for name in (options or {}).get("require", []):
        if name not in claims:
            raise MissingRequiredClaimError(name)
    if "exp" in claims and claims["exp"] <= time():
        raise ExpiredSignatureError("Signature has expired")
    return claims
