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


def test_loan_schemas():
    from app.schemas.loan import LoanCreate, LoanUpdate

    assert LoanCreate.model_validate({"bookId": 2}).days == 14 and LoanCreate.model_validate({"bookId": 2}).user_id is None
    for bad in ({"bookId": 2, "days": 0}, {"bookId": 2, "days": 61}, {"userId": 0, "bookId": 1}, {}):
        with pytest.raises(ValidationError):
            LoanCreate.model_validate(bad)
    assert LoanUpdate.model_validate({"returned": True}).returned is True
    with pytest.raises(ValidationError):
        LoanUpdate.model_validate({"returned": False})


GOOD = {"email": "a@b.co", "fullName": "Иван Петров", "password": "Книга2026"}


def test_register_valid_and_role_is_not_accepted():
    from app.schemas.auth import RegisterRequest

    request = RegisterRequest.model_validate(GOOD | {"role": "librarian"})
    assert "role" not in request.model_dump()  # mass assignment: роль из запроса не попадает в данные


@pytest.mark.parametrize("password", ["short1", "только буквы", "12345678", "Aa1" + "я" * 40, "        "])
def test_weak_passwords_rejected(password):
    from app.schemas.auth import RegisterRequest

    with pytest.raises(ValidationError):
        RegisterRequest.model_validate(GOOD | {"password": password})


@pytest.mark.parametrize("password", ["abcdefg1", "Книга2026", "p4ssw0rd!x"])
def test_reasonable_passwords_accepted(password):
    from app.schemas.auth import RegisterRequest

    assert RegisterRequest.model_validate(GOOD | {"password": password}).password == password


def test_bad_email_rejected():
    from app.schemas.auth import RegisterRequest

    with pytest.raises(ValidationError):
        RegisterRequest.model_validate(GOOD | {"email": "nope"})


def test_user_read_exposes_no_secrets():
    from datetime import UTC, datetime
    from types import SimpleNamespace as NS

    from app.schemas.user import UserRead

    user = NS(
        id=1, email="a@b.co", full_name="Иван", role="member", is_active=True, password_hash="$2b$secret", created_at=datetime.now(UTC)
    )
    dumped = UserRead.model_validate(user).model_dump(mode="json", by_alias=True)
    assert set(dumped) == {"id", "email", "fullName", "role", "createdAt"} and "secret" not in str(dumped)


def test_token_response_follows_oauth2_names():
    from app.schemas.auth import TokenResponse

    assert set(TokenResponse(access_token="a", refresh_token="r").model_dump()) == {"access_token", "refresh_token", "token_type"}
