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
        {"authorId": 0},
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
    patch = BookUpdate.model_validate({"copiesTotal": 4})
    assert patch.model_dump(exclude_unset=True) == {"copies_total": 4}


@pytest.mark.parametrize("body", [{}, {"title": None}, {"isbn": "bad"}])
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


def test_copies_available_is_not_client_input():
    # поле вычисляется из выдач; присланное клиентом значение игнорируется и не попадает в данные для записи
    assert "copies_available" not in BookCreate.model_validate(VALID | {"copiesAvailable": 1}).model_dump()


def test_loan_and_user_schemas():
    from app.schemas.loan import LoanCreate, LoanUpdate
    from app.schemas.user import UserCreate

    assert LoanCreate.model_validate({"userId": 1, "bookId": 2}).days == 14
    for bad in ({"userId": 1, "bookId": 2, "days": 0}, {"userId": 1, "bookId": 2, "days": 61}, {"userId": 0, "bookId": 1}):
        with pytest.raises(ValidationError):
            LoanCreate.model_validate(bad)
    assert LoanUpdate.model_validate({"returned": True}).returned is True
    with pytest.raises(ValidationError):
        LoanUpdate.model_validate({"returned": False})
    assert UserCreate.model_validate({"email": "a@b.co", "fullName": "Иван"}).email == "a@b.co"
    with pytest.raises(ValidationError):
        UserCreate.model_validate({"email": "nope", "fullName": "Иван"})
