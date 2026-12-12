"""Сквозные API-тесты на настоящей PostgreSQL. Запускаются, только если задана BOOKNEST_TEST_DATABASE_URL
(ОТДЕЛЬНАЯ база с применёнными миграциями: `alembic upgrade head`). Один раз на сессию база очищается и заполняется
db/seed.sql; каждый тест идёт в транзакции, которая откатывается. НЕ указывайте рабочую базу: она будет очищена."""

import os
from pathlib import Path

import pytest

URL = os.environ.get("BOOKNEST_TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="нужна BOOKNEST_TEST_DATABASE_URL")
if URL:
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    pytest.importorskip("sqlalchemy")

SEED = Path(__file__).resolve().parents[2] / "db" / "seed.sql"
NEW = {
    "title": "Мастер и Маргарита",
    "authorId": 1,
    "isbn": "978-1-4028-9462-6",
    "year": 1967,
    "genre": "fiction",
    "pages": 480,
    "copiesTotal": 2,
}


PASSWORD = "Книга2026"
SECRET = "0123456789abcdef0123456789abcdefXY"


@pytest.fixture(scope="session")
def db_engine():
    """Один раз на сессию: чистая тестовая БД с seed и двумя пользователями-с-паролем. Дальше тесты ничего не коммитят."""
    from sqlalchemy import create_engine, text

    from app.core.security import hash_password

    engine = create_engine(URL)
    with engine.begin() as conn:
        conn.exec_driver_sql("TRUNCATE loans, profiles, users, book_genres, books, genres, authors RESTART IDENTITY CASCADE")
        conn.exec_driver_sql(SEED.read_text(encoding="utf-8"))
        for email, role in (("lib@example.com", "librarian"), ("member@example.com", "member")):  # у seed-читателей пароля нет
            conn.execute(
                text("INSERT INTO users (email, full_name, password_hash, role) VALUES (:e, :n, :h, :r)"),
                {"e": email, "n": "Тест Тестов", "h": hash_password(PASSWORD), "r": role},
            )
    yield engine
    engine.dispose()


@pytest.fixture
def connection(db_engine):
    """Изоляция транзакцией: весь тест идёт во внешней транзакции, которая откатывается. commit() в сервисах
    закрывает только SAVEPOINT, поэтому порядок тестов и повторный прогон не влияют на результат."""
    conn = db_engine.connect()
    outer = conn.begin()
    yield conn
    outer.rollback()
    conn.close()


@pytest.fixture
def app(connection):
    from sqlalchemy.orm import sessionmaker

    from app.config import Settings
    from app.main import create_app

    factory = sessionmaker(bind=connection, expire_on_commit=False, join_transaction_mode="create_savepoint")
    return create_app(Settings(database_url=URL, secret_key=SECRET), factory)


def _login(app, email):
    from fastapi.testclient import TestClient

    client = TestClient(app, raise_server_exceptions=False)
    token = client.post("/api/v1/auth/token", data={"username": email, "password": PASSWORD}).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.fixture
def client(app):
    """Клиент от имени librarian: прежние сценарии каталога и выдач выполняются с правами библиотекаря."""
    return _login(app, "lib@example.com")


@pytest.fixture
def member(app):
    return _login(app, "member@example.com")


@pytest.fixture
def guest(app):
    from fastapi.testclient import TestClient

    return TestClient(app, raise_server_exceptions=False)


def test_list_envelope_sort_filters_in_db(client):
    body = client.get("/api/v1/books", params={"size": 5, "sort": "-year,title"}).json()
    assert set(body) == {"items", "total", "page", "size"} and body["total"] == 30 and len(body["items"]) == 5
    years = [b["year"] for b in body["items"]]
    assert years == sorted(years, reverse=True)
    assert client.get("/api/v1/books", params={"genre": "detective"}).json()["total"] == 7
    assert client.get("/api/v1/books", params={"q": "дюн"}).json()["total"] >= 4
    assert client.get("/api/v1/books", params={"available_only": True}).json()["total"] < 30


def test_pagination_is_stable_and_has_no_gaps(client):
    ids = []
    for page in (1, 2, 3):
        ids += [b["id"] for b in client.get("/api/v1/books", params={"page": page, "size": 10}).json()["items"]]
    assert len(ids) == len(set(ids)) == 30


def test_book_read_contract(client):
    book = client.get("/api/v1/books/1").json()
    assert book["genre"] == "science_fiction" and book["genres"][0] == "science_fiction"
    assert book["copiesTotal"] - book["copiesAvailable"] == 3  # три активные выдачи «Дюны» в seed


def test_create_201_duplicate_409_422(client):
    created = client.post("/api/v1/books", json=NEW)
    assert created.status_code == 201 and created.json()["isbn"] == "9781402894626"
    assert client.post("/api/v1/books", json=NEW).status_code == 409
    assert client.post("/api/v1/books", json=NEW | {"year": 1000}).status_code == 422
    assert client.post("/api/v1/books", json=NEW | {"authorId": 99, "isbn": "9780306406157"}).status_code in (409, 422)


def test_patch_partial_and_primary_genre_switch(client):
    r = client.patch("/api/v1/books/1", json={"genre": "fiction", "title": "Дюна (новое издание)"})
    assert r.status_code == 200 and r.json()["genre"] == "fiction" and r.json()["pages"] == 612
    assert client.patch("/api/v1/books/1", json={"copiesTotal": 2}).status_code == 422  # на руках 3


def test_delete_rules(client):
    assert client.delete("/api/v1/books/1").status_code == 409  # есть история выдач
    new_id = client.post("/api/v1/books", json=NEW).json()["id"]
    assert client.delete(f"/api/v1/books/{new_id}").status_code == 204
    assert client.get(f"/api/v1/books/{new_id}").status_code == 404
    assert client.delete("/api/v1/authors/1").status_code == 409


def test_loan_last_copy_conflict_and_return(client):
    book_id = 4  # «Бог-император Дюны»: 1 экземпляр, не выдавался
    first = client.post("/api/v1/loans", json={"userId": 9, "bookId": book_id})
    assert first.status_code == 201 and first.json()["status"] == "active"
    second = client.post("/api/v1/loans", json={"userId": 10, "bookId": book_id})
    assert second.status_code == 409
    assert client.get(f"/api/v1/books/{book_id}").json()["copiesAvailable"] == 0
    assert client.patch(f"/api/v1/loans/{first.json()['id']}", json={"returned": True}).json()["status"] == "returned"
    assert client.post("/api/v1/loans", json={"userId": 10, "bookId": book_id}).status_code == 201


def test_loan_404_and_overdue_filter(client):
    assert client.post("/api/v1/loans", json={"userId": 999, "bookId": 1}).status_code == 404
    assert client.post("/api/v1/loans", json={"userId": 1, "bookId": 999}).status_code == 404
    assert client.get("/api/v1/loans", params={"status": "overdue"}).json()["total"] == 5


def test_no_n_plus_one_on_book_list(client, connection):
    from sqlalchemy import event

    statements: list[str] = []
    event.listen(connection, "before_cursor_execute", lambda *a: statements.append(a[2]))
    assert client.get("/api/v1/books", params={"size": 30}).status_code == 200
    # count + книги + selectinload(author) + selectinload(genre_links) + selectinload(genre): число не растёт с размером страницы
    assert len(statements) <= 6, statements


def test_guest_and_member_cannot_change_catalog(guest, member):
    assert guest.post("/api/v1/books", json=NEW).status_code == 401
    assert member.post("/api/v1/books", json=NEW).status_code == 403
    assert member.delete("/api/v1/books/1").status_code == 403
    assert guest.get("/api/v1/books").status_code == 200  # чтение каталога открыто


def test_member_takes_book_for_self_and_cannot_see_foreign_loans(client, member):
    me = member.get("/api/v1/auth/me").json()
    loan = member.post("/api/v1/loans", json={"bookId": 4})
    assert loan.status_code == 201 and loan.json()["userId"] == me["id"]
    assert member.post("/api/v1/loans", json={"bookId": 5, "userId": 1}).status_code == 403
    foreign = client.post("/api/v1/loans", json={"userId": 1, "bookId": 5}).json()["id"]
    assert member.get(f"/api/v1/loans/{foreign}").status_code == 404
    assert member.patch(f"/api/v1/loans/{foreign}", json={"returned": True}).status_code == 404
    assert [x["userId"] for x in member.get("/api/v1/loans", params={"user_id": 1}).json()["items"]] == [me["id"]]


def test_login_errors_and_refresh(guest):
    bad = guest.post("/api/v1/auth/token", data={"username": "lib@example.com", "password": "Неверный1"})
    unknown = guest.post("/api/v1/auth/token", data={"username": "nobody@example.com", "password": "Неверный1"})
    assert bad.status_code == unknown.status_code == 401 and bad.json() == unknown.json()
    tokens = guest.post("/api/v1/auth/token", data={"username": "lib@example.com", "password": PASSWORD}).json()
    assert guest.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 200
    assert guest.post("/api/v1/auth/refresh", json={"refresh_token": tokens["access_token"]}).status_code == 401


def test_register_makes_member_and_hides_hash(guest):
    body = {"email": "new@example.com", "fullName": "Новый Читатель", "password": PASSWORD, "role": "librarian"}
    created = guest.post("/api/v1/auth/register", json=body)
    assert created.status_code == 201 and created.json()["role"] == "member" and "password" not in str(created.json()).lower()
    assert guest.post("/api/v1/auth/register", json=body).status_code == 409


# ---- ЛР 10: единый формат ошибки ----
def _assert_error(response, status, code):
    body = response.json()
    assert response.status_code == status and set(body) == {"code", "message", "details", "request_id"}
    assert body["code"] == code and isinstance(body["details"], list)
    assert body["request_id"] == response.headers["x-request-id"]  # id из тела совпадает с заголовком — по нему ищут запись в логе
    assert "Traceback" not in response.text
    return body


def test_every_error_status_uses_one_format(client, guest, member):
    _assert_error(client.get("/api/v1/books/99999"), 404, "not_found")
    _assert_error(client.get("/api/v1/no-such-route"), 404, "not_found")
    _assert_error(guest.post("/api/v1/books", json=NEW), 401, "unauthorized")
    _assert_error(member.post("/api/v1/books", json=NEW), 403, "forbidden")
    client.post("/api/v1/books", json=NEW)
    _assert_error(client.post("/api/v1/books", json=NEW), 409, "conflict")
    invalid = _assert_error(client.post("/api/v1/books", json={"title": ""}), 422, "validation_error")
    assert {tuple(d["loc"])[:2] for d in invalid["details"]} >= {("body", "title"), ("body", "authorId")}
    assert all(set(d) == {"loc", "msg", "type"} for d in invalid["details"])  # input не возвращается


def test_client_request_id_is_echoed(client):
    response = client.get("/api/v1/books/99999", headers={"X-Request-ID": "demo-req-0001"})
    assert response.headers["x-request-id"] == response.json()["request_id"] == "demo-req-0001"


def test_isolation_a_creates_book(client):
    assert client.post("/api/v1/books", json=NEW).status_code == 201
    assert client.get("/api/v1/books").json()["total"] == 31


def test_isolation_b_sees_clean_catalog(client):
    # выполняется до или после test_isolation_a — результат один и тот же: прежний 201 не оставил следов
    assert client.get("/api/v1/books").json()["total"] == 30
    assert client.post("/api/v1/books", json=NEW).status_code == 201


def test_full_scenario_member_and_librarian(guest, client):
    reg = {"email": "flow@example.com", "fullName": "Сквозной Сценарий", "password": PASSWORD}
    assert guest.post("/api/v1/auth/register", json=reg).status_code == 201
    token = guest.post("/api/v1/auth/token", data={"username": reg["email"], "password": PASSWORD}).json()["access_token"]
    guest.headers["Authorization"] = f"Bearer {token}"
    assert guest.get("/api/v1/books").json()["total"] == 30
    book = client.post("/api/v1/books", json=NEW).json()  # создаёт библиотекарь
    assert client.patch(f"/api/v1/books/{book['id']}", json={"title": "Мастер и Маргарита. Издание 2"}).status_code == 200
    loan = guest.post("/api/v1/loans", json={"bookId": book["id"]})
    assert loan.status_code == 201
    assert guest.get(f"/api/v1/books/{book['id']}").json()["copiesAvailable"] == NEW["copiesTotal"] - 1
    assert guest.patch(f"/api/v1/loans/{loan.json()['id']}", json={"returned": True}).json()["status"] == "returned"
