import base64
import json
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.errors import UnauthorizedError
from app.core.security import create_token, decode_token, hash_password, verify_password

SECRET = "k" * 16 + "0123456789abcdef"


def test_hash_is_salted_and_not_plain():
    first, second = hash_password("Книга2026"), hash_password("Книга2026")
    assert first != second and "Книга2026" not in first
    assert verify_password("Книга2026", first) and not verify_password("другой1", first)


@pytest.mark.parametrize("stored", ["!", "", "plaintext", "$1$bad"])
def test_unusable_hash_never_verifies(stored):
    assert verify_password("anything1", stored) is False


def test_payload_has_only_allowed_claims():
    token = create_token(7, "member", "access", SECRET, timedelta(minutes=15))
    claims = jwt.decode(token, SECRET, algorithms=["HS256"])
    assert set(claims) == {"sub", "role", "exp", "iat", "type"}
    assert claims["sub"] == "7" and claims["type"] == "access" and claims["exp"] - claims["iat"] == 900


def test_roundtrip():
    payload = decode_token(create_token(7, "librarian", "access", SECRET, timedelta(minutes=15)), SECRET, "access")
    assert (payload.user_id, payload.role, payload.type) == (7, "librarian", "access")


def test_expired_token_rejected():
    old = datetime.now(UTC) - timedelta(hours=1)
    token = create_token(1, "member", "access", SECRET, timedelta(minutes=15), now=old)
    with pytest.raises(UnauthorizedError):
        decode_token(token, SECRET, "access")


def test_wrong_secret_and_tampering_rejected():
    token = create_token(1, "member", "access", SECRET, timedelta(minutes=15))
    with pytest.raises(UnauthorizedError):
        decode_token(token, "z" * 32, "access")
    head, body, sig = token.split(".")
    forged = json.loads(base64.urlsafe_b64decode(body + "=="))
    forged["role"] = "librarian"
    body2 = base64.urlsafe_b64encode(json.dumps(forged).encode()).rstrip(b"=").decode()
    with pytest.raises(UnauthorizedError):
        decode_token(f"{head}.{body2}.{sig}", SECRET, "access")


def test_refresh_is_not_an_access_token_and_vice_versa():
    refresh = create_token(1, "member", "refresh", SECRET, timedelta(days=7))
    access = create_token(1, "member", "access", SECRET, timedelta(minutes=15))
    with pytest.raises(UnauthorizedError):
        decode_token(refresh, SECRET, "access")
    with pytest.raises(UnauthorizedError):
        decode_token(access, SECRET, "refresh")


def test_alg_none_token_rejected():
    def b64(data: dict) -> str:
        return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()

    exp = int((datetime.now(UTC) + timedelta(hours=1)).timestamp())
    unsigned = f"{b64({'alg': 'none', 'typ': 'JWT'})}.{b64({'sub': '1', 'role': 'librarian', 'type': 'access', 'iat': 1, 'exp': exp})}."
    with pytest.raises(UnauthorizedError):
        decode_token(unsigned, SECRET, "access")


@pytest.mark.parametrize("missing", ["sub", "exp", "iat", "type"])
def test_token_without_required_claim_rejected(missing):
    claims = {"sub": "1", "role": "member", "iat": 1, "exp": int(datetime.now(UTC).timestamp()) + 600, "type": "access"}
    del claims[missing]
    with pytest.raises(UnauthorizedError):
        decode_token(jwt.encode(claims, SECRET, algorithm="HS256"), SECRET, "access")


@pytest.mark.parametrize("garbage", ["", "abc", "a.b.c", "....", "Bearer x"])
def test_garbage_rejected_without_leaking_reason(garbage):
    with pytest.raises(UnauthorizedError) as exc:
        decode_token(garbage, SECRET, "access")
    assert exc.value.message == "Недействительный или просроченный токен"
