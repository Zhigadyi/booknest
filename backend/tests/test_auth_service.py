from datetime import timedelta
from types import SimpleNamespace as NS

import pytest

import app.services.auth as auth_module
from app.core.errors import ConflictError, TooManyRequestsError, UnauthorizedError
from app.core.ratelimit import FailureLimiter
from app.core.security import create_token, decode_token, hash_password
from app.services.auth import INVALID_CREDENTIALS, AuthService

SECRET = "s" * 8 + "abcdefgh12345678abcdefgh"
PASSWORD = "Книга2026"


class FakeUsers:
    def __init__(self) -> None:
        self.items: dict[int, NS] = {}

    def add_user(self, role="member", active=True, email="reader@example.com", password=PASSWORD):
        user = NS(
            id=len(self.items) + 1, email=email, full_name="Тест Тестов", role=role, is_active=active, password_hash=hash_password(password)
        )
        self.items[user.id] = user
        return user

    def get(self, user_id):
        return self.items.get(user_id)

    def get_by_email(self, email):
        return next((u for u in self.items.values() if u.email.lower() == email.lower()), None)

    def email_taken(self, email):
        return self.get_by_email(email) is not None

    def add(self, user):
        user.id = len(self.items) + 1
        user.is_active = True
        self.items[user.id] = user
        return user


class FakeDb:
    commits = 0

    def commit(self):
        FakeDb.commits += 1


@pytest.fixture
def users():
    return FakeUsers()


@pytest.fixture
def clock():
    return NS(now=1000.0)


@pytest.fixture
def service(users, clock):
    limiter = FailureLimiter(5, 300, clock=lambda: clock.now)
    return AuthService(users, FakeDb(), SECRET, 15, 7, limiter, FailureLimiter(20, 300, clock=lambda: clock.now))


def test_register_forces_member_and_stores_only_hash(service, users):
    user = service.register("new@example.com", "Новый Читатель", PASSWORD)
    assert user.role == "member" and user.password_hash != PASSWORD and PASSWORD not in user.password_hash


def test_register_duplicate_email_case_insensitive_is_409(service, users):
    users.add_user(email="Reader@Example.com")
    with pytest.raises(ConflictError):
        service.register("reader@example.com", "Дубль Дублёв", PASSWORD)


def test_login_success_returns_access_and_refresh(service, users):
    user = users.add_user()
    access, refresh = service.login("reader@example.com", PASSWORD, "1.1.1.1")
    assert decode_token(access, SECRET, "access").user_id == user.id
    assert decode_token(refresh, SECRET, "refresh").user_id == user.id


@pytest.mark.parametrize(
    "email,password,active",
    [("nobody@example.com", PASSWORD, True), ("reader@example.com", "Неверный1", True), ("reader@example.com", PASSWORD, False)],
)
def test_every_failure_gives_the_same_message(service, users, email, password, active):
    users.add_user(active=active)
    with pytest.raises(UnauthorizedError) as exc:
        service.login(email, password, "1.1.1.2")
    assert exc.value.message == INVALID_CREDENTIALS and exc.value.status_code == 401


def test_unknown_email_still_spends_a_bcrypt_verification(service, monkeypatch):
    calls = []
    monkeypatch.setattr(auth_module, "verify_password", lambda p, h: calls.append(h) or False)
    with pytest.raises(UnauthorizedError):
        service.login("nobody@example.com", PASSWORD, "1.1.1.3")
    assert len(calls) == 1  # время ответа не выдаёт отсутствие такого e-mail


def test_locked_account_with_bang_hash_cannot_login(service, users):
    users.add_user().password_hash = "!"
    with pytest.raises(UnauthorizedError):
        service.login("reader@example.com", "!", "1.1.1.4")


def test_rate_limit_blocks_even_correct_password_then_expires(service, users, clock):
    users.add_user()
    for _ in range(5):
        with pytest.raises(UnauthorizedError):
            service.login("reader@example.com", "Неверный1", "1.1.1.5")
    with pytest.raises(TooManyRequestsError) as exc:
        service.login("reader@example.com", PASSWORD, "1.1.1.5")
    assert exc.value.status_code == 429 and exc.value.retry_after > 0
    clock.now += 301
    service.login("reader@example.com", PASSWORD, "1.1.1.5")


def test_success_resets_failure_counter(service, users):
    users.add_user()
    for _ in range(4):
        with pytest.raises(UnauthorizedError):
            service.login("reader@example.com", "Неверный1", "1.1.1.6")
    service.login("reader@example.com", PASSWORD, "1.1.1.6")
    for _ in range(4):
        with pytest.raises(UnauthorizedError):
            service.login("reader@example.com", "Неверный1", "1.1.1.6")


def test_limit_is_per_key(service, users):
    users.add_user()
    for _ in range(5):
        with pytest.raises(UnauthorizedError):
            service.login("reader@example.com", "Неверный1", "1.1.1.7")
    service.login("reader@example.com", PASSWORD, "1.1.1.8")


def test_refresh_gives_new_access_but_rejects_access_token(service, users):
    user = users.add_user()
    access, refresh = service.login("reader@example.com", PASSWORD, "k")
    assert decode_token(service.refresh(refresh), SECRET, "access").user_id == user.id
    with pytest.raises(UnauthorizedError):
        service.refresh(access)


def test_refresh_fails_after_user_deactivated_or_deleted(service, users):
    user = users.add_user()
    _, refresh = service.login("reader@example.com", PASSWORD, "k")
    user.is_active = False
    with pytest.raises(UnauthorizedError):
        service.refresh(refresh)
    del users.items[user.id]
    with pytest.raises(UnauthorizedError):
        service.refresh(refresh)


def test_access_token_cannot_be_used_as_refresh_for_user_lookup(service, users):
    users.add_user()
    refresh = create_token(1, "member", "refresh", SECRET, timedelta(days=7))
    with pytest.raises(UnauthorizedError):
        service.user_from_access_token(refresh)


def test_privileges_come_from_db_not_from_token(service, users):
    user = users.add_user(role="librarian")
    access, _ = service.login("reader@example.com", PASSWORD, "k")
    user.role = "member"  # разжалован после выдачи токена
    assert service.user_from_access_token(access).role == "member"
    user.is_active = False
    with pytest.raises(UnauthorizedError):
        service.user_from_access_token(access)


def test_one_ip_cannot_guess_across_many_accounts(service, users):
    for index in range(20):
        users.add_user(email=f"user{index}@example.com")
    for index in range(20):  # по одной попытке на каждый из 20 аккаунтов — пара IP+e-mail лимит не срабатывает
        with pytest.raises(UnauthorizedError):
            service.login(f"user{index}@example.com", "Неверный1", "9.9.9.9")
    with pytest.raises(TooManyRequestsError):
        service.login("user0@example.com", PASSWORD, "9.9.9.9")  # 21-я попытка с этого IP блокируется даже с верным паролем
    service.login("user0@example.com", PASSWORD, "8.8.8.8")  # с другого адреса — можно
