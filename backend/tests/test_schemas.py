import pytest
from pydantic import ValidationError

from app.schemas.author import AuthorCreate, AuthorUpdate
from app.schemas.book import BookCreate, BookUpdate

VALID = {
    "title": "Дюна",
    "authorId": 1,
    "isbn": "978-0-306-40615-7",
    "year": 1965,
    "genre": "science_fiction",
    "pages": 612,
    "copiesTotal": 3,
    "copiesAvailable": 2,
}


def make(**over):
    return BookCreate.model_validate(VALID | over)


def test_valid_book_normalizes_isbn():
    assert make().isbn == "9780306406157"


def test_snake_case_names_also_accepted():
    assert BookCreate.model_validate({**VALID, "author_id": 1}).author_id == 1


@pytest.mark.parametrize(
    "over",
    [
        {"title": ""},
        {"title": " "},
        {"isbn": "123"},
        {"isbn": "9780306406158"},
        {"year": 1000},
        {"year": 3000},
        {"genre": "cooking"},
        {"pages": 0},
        {"copiesTotal": 0},
        {"copiesAvailable": -1},
        {"authorId": 0},
        {"copiesTotal": 1, "copiesAvailable": 2},
    ],
)
def test_invalid_book(over):
    with pytest.raises(ValidationError):
        make(**over)


def test_missing_required_fields():
    with pytest.raises(ValidationError) as exc:
        BookCreate.model_validate({})
    assert {e["loc"][0] for e in exc.value.errors()} >= {"title", "authorId", "isbn", "year"}


def test_patch_only_set_fields_are_reported():
    patch = BookUpdate.model_validate({"copiesAvailable": 1})
    assert patch.model_dump(exclude_unset=True) == {"copies_available": 1}


@pytest.mark.parametrize("body", [{}, {"title": None}, {"copiesTotal": 1, "copiesAvailable": 5}, {"isbn": "bad"}])
def test_invalid_patch(body):
    with pytest.raises(ValidationError):
        BookUpdate.model_validate(body)


def test_author_validators():
    assert AuthorCreate.model_validate({"name": "Фрэнк Герберт"}).bio == ""
    for bad in ({"name": "A"}, {"name": "R2D2"}, {"name": "Имя", "birthYear": 0}):
        with pytest.raises(ValidationError):
            AuthorCreate.model_validate(bad)
    with pytest.raises(ValidationError):
        AuthorUpdate.model_validate({})
    assert AuthorUpdate.model_validate({"country": None}).model_dump(exclude_unset=True) == {"country": None}
