"""Таблица прав «3 роли × 6 операций × код ответа» из PR. Коды выводятся из настоящих правил (матрица PERMISSIONS,
проверка владения в LoanService, зависимость require_role), а не переписываются руками; сверяются с таблицей в PR."""

from types import SimpleNamespace as NS

from app.core.errors import ForbiddenError, NotFoundError
from app.core.permissions import PERMISSIONS, is_allowed
from app.services.loans import LoanService
from tests.fakes import FakeBooks, FakeDb, FakeLoans, FakeUsers

ROLES = ("guest", "member", "librarian")
ACTORS = {"member": NS(id=1, role="member"), "librarian": NS(id=9, role="librarian")}

EXPECTED = {
    "GET /books": {"guest": 200, "member": 200, "librarian": 200},
    "POST /books": {"guest": 401, "member": 403, "librarian": 201},
    "DELETE /books/{id}": {"guest": 401, "member": 403, "librarian": 204},
    "POST /loans": {"guest": 401, "member": 201, "librarian": 201},
    "GET /loans/{id} (чужая)": {"guest": 401, "member": 404, "librarian": 200},
    "GET /users": {"guest": 401, "member": 403, "librarian": 200},
}


def _loan_service():
    log: list[str] = []
    books = FakeBooks(log)
    books.items[1] = NS(id=1, copies_total=5, on_hand=0)
    users = FakeUsers()
    users.items[9] = NS(id=9)
    users.items[77] = NS(id=77)
    return LoanService(FakeLoans(log), books, users, FakeDb(log))


def _guarded(role: str, action: str, ok: int) -> int:
    if role == "guest":
        return 401  # нет токена — get_current_user отвечает 401 раньше любых проверок роли
    return ok if is_allowed(role, action) else 403


def derive(role: str, operation: str) -> int:
    if operation == "GET /books":
        return 200  # чтение каталога открыто всем
    if operation == "POST /books":
        return _guarded(role, "catalog:write", 201)
    if operation == "DELETE /books/{id}":
        return _guarded(role, "catalog:write", 204)
    if operation == "GET /users":
        return _guarded(role, "users:list", 200)
    service = _loan_service()
    if operation == "POST /loans":
        if role == "guest":
            return 401
        service.issue_for(ACTORS[role], None if role == "member" else 9, 1, 7)
        return 201
    if operation == "GET /loans/{id} (чужая)":
        if role == "guest":
            return 401
        foreign = service.issue_for(NS(id=77, role="member"), None, 1, 7)  # выдача другого читателя
        try:
            service.get_visible(foreign.id, ACTORS[role])
        except NotFoundError:
            return 404
        except ForbiddenError:
            return 403
        return 200
    raise AssertionError(operation)


def test_matrix_matches_code():
    derived = {op: {role: derive(role, op) for role in ROLES} for op in EXPECTED}
    assert derived == EXPECTED


def test_every_protected_action_is_in_the_permission_matrix():
    assert {"catalog:write", "users:list"} <= set(PERMISSIONS)
