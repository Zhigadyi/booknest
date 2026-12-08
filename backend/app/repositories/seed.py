"""Демо-данные. ISBN совпадают с заглушкой клиента из ЛР 6 (9780306406157 занят)."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.repositories.store import Store

AUTHORS = [
    {"name": "Фрэнк Герберт", "birth_year": 1920, "country": "США", "bio": "Автор цикла «Дюна»."},
    {"name": "Аркадий Стругацкий", "birth_year": 1925, "country": "СССР", "bio": ""},
    {"name": "Агата Кристи", "birth_year": 1890, "country": "Великобритания", "bio": "Королева детектива."},
]
BOOKS = [
    {
        "title": "Дюна",
        "author_id": 1,
        "isbn": "9780306406157",
        "year": 1965,
        "genre": "science_fiction",
        "pages": 612,
        "copies_total": 3,
        "copies_available": 2,
        "description": "Сага о планете Арракис.",
    },
    {
        "title": "Пикник на обочине",
        "author_id": 2,
        "isbn": "9780765317483",
        "year": 1972,
        "genre": "science_fiction",
        "pages": 224,
        "copies_total": 2,
        "copies_available": 0,
        "description": "",
    },
    {
        "title": "Убийство в «Восточном экспрессе»",
        "author_id": 3,
        "isbn": "9780062693662",
        "year": 1934,
        "genre": "detective",
        "pages": 256,
        "copies_total": 4,
        "copies_available": 4,
        "description": "",
    },
]


def seed(store: "Store") -> None:
    for author in AUTHORS:
        store.authors.create(dict(author))
    for book in BOOKS:
        store.books.create(dict(book))
