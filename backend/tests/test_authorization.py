"""Права: матрица ролей, проверка владения выдачей (IDOR), CORS, правила настроек."""

import asyncio
from types import SimpleNamespace as NS

import pytest
from starlette.applications import Starlette

from app.core.cors import configure_cors
from app.core.errors import ForbiddenError, NotFoundError, UnprocessableError
from app.core.permissions import PERMISSIONS, is_allowed
from app.core.settings_rules import check_origins, check_secret
from app.services.loans import LoanService
from tests.conftest import T0
from tests.fakes import FakeBooks, FakeDb, FakeLoans, FakeUsers

MEMBER = NS(id=1, role="member")
OTHER = NS(id=2, role="member")
LIBRARIAN = NS(id=9, role="librarian")


@pytest.fixture
def loans_env():
    log = []
    books = FakeBooks(log)
    books.items[1] = NS(id=1, copies_total=5, on_hand=0)
    users = FakeUsers()
    users.items[9] = NS(id=9)
    loans = FakeLoans(log)
    return LoanService(loans, books, users, FakeDb(log), clock=lambda: T0), loans


def test_permission_matrix_catalog_and_users():
    assert is_allowed("librarian", "catalog:write") and not is_allowed("member", "catalog:write")
    assert is_allowed("librarian", "users:list") and not is_allowed("member", "users:list")
    assert is_allowed("member", "loans:issue") and is_allowed("member", "loans:read")


def test_unknown_action_and_role_are_denied_by_default():
    assert not is_allowed("member", "catalog:delete-everything") and not is_allowed("guest", "loans:read")
    assert set().union(*PERMISSIONS.values()) <= {"member", "librarian"}


def test_member_issue_always_for_self(loans_env):
    service, loans = loans_env
    assert service.issue_for(MEMBER, None, 1, 7).user_id == 1
    with pytest.raises(ForbiddenError):
        service.issue_for(MEMBER, 2, 1, 7)


def test_librarian_issue_requires_reader(loans_env):
    service, _ = loans_env
    with pytest.raises(UnprocessableError) as exc:
        service.issue_for(LIBRARIAN, None, 1, 7)
    assert exc.value.loc == ("body", "userId")
    assert service.issue_for(LIBRARIAN, 9, 1, 7).user_id == 9


def test_idor_foreign_loan_is_404_for_get_and_return(loans_env):
    service, loans = loans_env
    mine = service.issue_for(MEMBER, None, 1, 7)
    with pytest.raises(NotFoundError):  # не 403: чужая выдача «не существует»
        service.get_visible(mine.id, OTHER)
    with pytest.raises(NotFoundError):
        service.give_back_for(OTHER, mine.id)
    assert mine.returned_at is None  # чужой возврат ничего не изменил
    assert service.get_visible(mine.id, MEMBER) is mine
    assert service.get_visible(mine.id, LIBRARIAN) is mine


def test_foreign_and_missing_have_same_message(loans_env):
    service, _ = loans_env
    mine = service.issue_for(MEMBER, None, 1, 7)
    messages = []
    for loan_id in (mine.id, 999):
        with pytest.raises(NotFoundError) as exc:
            service.get_visible(loan_id, OTHER)
        messages.append(exc.value.message)
    assert messages[0] == messages[1]


def test_list_scope_member_cannot_widen_via_user_id(loans_env):
    service, loans = loans_env
    seen = {}
    service.search = lambda status, user_id, offset, limit: seen.update(user_id=user_id) or ([], 0)
    service.list_for(MEMBER, None, 2, 0, 20)  # просит чужие выдачи
    assert seen["user_id"] == 1
    service.list_for(LIBRARIAN, None, 2, 0, 20)
    assert seen["user_id"] == 2
    service.list_for(LIBRARIAN, None, None, 0, 20)
    assert seen["user_id"] is None


# --- CORS ---
async def _asgi(app, method, headers, path="/x"):
    sent, queue = [], [{"type": "http.request", "body": b""}]

    async def receive():
        return queue.pop(0) if queue else {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    scope = {
        "type": "http",
        "method": method,
        "path": path,
        "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
        "query_string": b"",
        "scheme": "http",
        "server": ("t", 80),
        "client": ("c", 1),
        "root_path": "",
        "http_version": "1.1",
    }
    await app(scope, receive, send)
    start = next(m for m in sent if m["type"] == "http.response.start")
    return start["status"], {k.decode().lower(): v.decode() for k, v in start["headers"]}


@pytest.fixture
def cors_app():
    from starlette.responses import PlainTextResponse
    from starlette.routing import Route

    async def ok(request):
        return PlainTextResponse("ok")

    app = Starlette(routes=[Route("/x", ok, methods=["GET", "POST"])])
    configure_cors(app, ["http://localhost:5173"])
    return app


PREFLIGHT = {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "authorization,content-type"}


def test_cors_allowed_origin_preflight_and_request(cors_app):
    status, headers = asyncio.run(_asgi(cors_app, "OPTIONS", {"Origin": "http://localhost:5173", **PREFLIGHT}))
    assert status == 200 and headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-credentials" not in headers and headers["access-control-allow-origin"] != "*"
    _, headers = asyncio.run(_asgi(cors_app, "GET", {"Origin": "http://localhost:5173"}))
    assert headers["access-control-allow-origin"] == "http://localhost:5173"


@pytest.mark.parametrize("origin", ["http://evil.example", "http://localhost:5174", "https://localhost:5173", "null"])
def test_cors_foreign_origin_gets_no_allow_header(cors_app, origin):
    status, headers = asyncio.run(_asgi(cors_app, "OPTIONS", {"Origin": origin, **PREFLIGHT}))
    assert status == 400 and "access-control-allow-origin" not in headers
    _, headers = asyncio.run(_asgi(cors_app, "GET", {"Origin": origin}))
    assert "access-control-allow-origin" not in headers


# --- правила настроек ---
@pytest.mark.parametrize("bad", ["*", "http://*.example.com", "localhost:5173", "http://localhost:5173/", "ftp://x"])
def test_wildcard_and_sloppy_origins_rejected(bad):
    with pytest.raises(ValueError):
        check_origins([bad])


def test_explicit_origins_pass():
    assert check_origins(["http://localhost:5173", "https://booknest.example"]) == ["http://localhost:5173", "https://booknest.example"]


@pytest.mark.parametrize("bad", ["change-me-change-me-change-me-1234", "secret" * 8, "a" * 40, "Your-key-here-123456789012345678"])
def test_placeholder_secrets_rejected(bad):
    with pytest.raises(ValueError):
        check_secret(bad)


def test_random_secret_passes():
    assert check_secret("3f9c1a7be2d84c5f90ab6e17d2c4a8f1") == "3f9c1a7be2d84c5f90ab6e17d2c4a8f1"
