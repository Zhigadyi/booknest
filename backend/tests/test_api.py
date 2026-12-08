"""HTTP-сценарии через TestClient. Требуют fastapi и httpx (requirements-dev.txt); без них пропускаются."""

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402
from app.repositories.store import Store  # noqa: E402

NEW = {
    "title": "Мастер и Маргарита",
    "authorId": 1,
    "isbn": "9781402894626",
    "year": 1967,
    "genre": "fiction",
    "pages": 480,
    "copiesTotal": 2,
    "copiesAvailable": 2,
}


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(Settings(seed_demo_data=False), Store(with_demo_data=True)), raise_server_exceptions=False)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "version": "0.7.0"}


def test_list_envelope_and_filters(client):
    body = client.get("/api/v1/books", params={"size": 2, "sort": "-year"}).json()
    assert set(body) == {"items", "total", "page", "size"} and body["total"] == 3 and len(body["items"]) == 2
    assert client.get("/api/v1/books", params={"available_only": True}).json()["total"] == 2


def test_create_201_then_duplicate_409(client):
    created = client.post("/api/v1/books", json=NEW)
    assert created.status_code == 201 and created.json()["isbn"] == "9781402894626"
    assert client.post("/api/v1/books", json=NEW).status_code == 409


def test_validation_422_list_of_errors(client):
    r = client.post("/api/v1/books", json=NEW | {"year": 1000, "isbn": "1"})
    assert r.status_code == 422 and isinstance(r.json()["detail"], list)


def test_unknown_author_422_business_rule(client):
    r = client.post("/api/v1/books", json=NEW | {"authorId": 99})
    assert r.status_code == 422 and r.json()["detail"][0]["loc"] == ["body", "authorId"]


def test_patch_partial_and_delete(client):
    r = client.patch("/api/v1/books/1", json={"copiesAvailable": 0})
    assert r.status_code == 200 and r.json()["copiesAvailable"] == 0 and r.json()["title"] == "Дюна"
    d = client.delete("/api/v1/books/1")
    assert d.status_code == 204 and d.content == b""
    assert client.get("/api/v1/books/1").status_code == 404


def test_bad_sort_and_paging(client):
    assert client.get("/api/v1/books", params={"sort": "price"}).status_code == 422
    assert client.get("/api/v1/books", params={"size": 1000}).status_code == 422
    assert client.get("/api/v1/books", params={"page": 0}).status_code == 422


def test_author_books_and_404(client):
    assert client.get("/api/v1/authors/1/books").json()["total"] == 1
    assert client.get("/api/v1/authors/99/books").status_code == 404


def test_author_with_books_409(client):
    assert client.delete("/api/v1/authors/1").status_code == 409


def test_unexpected_error_hides_details(client):
    client.app.state.store = None  # ломаем хранилище
    r = client.get("/api/v1/books")
    assert r.status_code == 500 and r.json() == {"detail": "Внутренняя ошибка сервера"}
