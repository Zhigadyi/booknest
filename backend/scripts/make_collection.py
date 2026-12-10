"""Генерирует коллекцию Postman v2.1 с 6 обязательными сценариями: docs/lab7/api-collection.json."""

import json
from pathlib import Path
from typing import Any

BASE = "{{baseUrl}}/api/v1"
NEW = {
    "title": "Мастер и Маргарита",
    "authorId": 1,
    "isbn": "978-1-4028-9462-6",
    "year": 1967,
    "genre": "fiction",
    "pages": 480,
    "copiesTotal": 2,
    "description": "",
}


def req(name: str, method: str, path: str, body: dict[str, Any] | None = None, expect: int = 200) -> dict[str, Any]:
    item = {
        "name": name,
        "request": {
            "method": method,
            "header": [{"key": "Content-Type", "value": "application/json"}],
            "url": {"raw": BASE + path},
        },
        "event": [
            {"listen": "test", "script": {"exec": [f"pm.test('status {expect}', () => pm.response.to.have.status({expect}));"]}}
        ],
    }
    if body is not None:
        item["request"]["body"] = {"mode": "raw", "raw": json.dumps(body, ensure_ascii=False, indent=2)}
    return item


items = [
    req("1. Создание книги (201)", "POST", "/books", NEW, 201),
    req("2. Дубль ISBN (409)", "POST", "/books", NEW, 409),
    req("3. Нарушение ограничения: год 1000, ISBN «1» (422)", "POST", "/books", NEW | {"year": 1000, "isbn": "1"}, 422),
    req("4. Чтение (200)", "GET", "/books/1", None, 200),
    req("5. Частичное обновление (200)", "PATCH", "/books/1", {"copiesTotal": 5}, 200),
    req("6. Удаление (204)", "DELETE", "/books/3", None, 204),
    req("Список с фильтрами и сортировкой", "GET", "/books?q=дюна&available_only=false&sort=-year,title&page=1&size=10"),
    req("Книги автора", "GET", "/authors/1/books"),
    req("7. Выдача книги (201)", "POST", "/loans", {"userId": 9, "bookId": 4, "days": 14}, 201),
    req("8. Выдача последнего экземпляра второму читателю (409)", "POST", "/loans", {"userId": 10, "bookId": 4}, 409),
    req("9. Возврат книги (200)", "PATCH", "/loans/21", {"returned": True}, 200),
    req("Просроченные выдачи", "GET", "/loans?status=overdue"),
]
collection = {
    "info": {"name": "BookNest API (ЛР 7)", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "variable": [{"key": "baseUrl", "value": "http://localhost:8000"}],
    "item": items,
}
out = Path(__file__).resolve().parents[2] / "docs" / "lab7" / "api-collection.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(collection, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(out)
