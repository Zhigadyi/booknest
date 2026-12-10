"""Правила предметной области: сервисы с фейковыми репозиториями (без БД и ORM)."""

from datetime import timedelta
from types import SimpleNamespace as NS

import pytest

from app.core.errors import ConflictError, NotFoundError, UnprocessableError
from app.services.authors import AuthorService
from app.services.books import BookService
from app.services.loans import LoanService
from tests.conftest import T0
from tests.fakes import FakeAuthors, FakeBooks, FakeDb, FakeGenres, FakeLoans, FakeUsers

BOOK = {"title": "Т", "author_id": 1, "isbn": "9780306406157", "year": 2000, "genre": "fiction", "pages": 10, "copies_total": 2}


@pytest.fixture
def log():
    return []


@pytest.fixture
def books(log):
    return FakeBooks(log)


@pytest.fixture
def book_service(books, log):
    return BookService(books, FakeAuthors(), FakeGenres(), FakeDb(log))


def put_book(books, **over):
    book = NS(id=1, isbn="9780306406157", author_id=1, copies_total=2, on_hand=0, title="Т", genre_links=[], **over)
    books.items[book.id] = book
    return book


def test_create_commits_once_and_sets_primary_genre(book_service, books, log):
    created = book_service.create(dict(BOOK))
    assert log.count("commit") == 1 and log.index("add") < log.index("commit")
    assert [(link.genre.code, link.is_primary) for link in books.added[0].genre_links] == [("fiction", True)]
    assert created.id == 1


def test_create_unknown_author_is_422_before_any_write(book_service, log):
    with pytest.raises(UnprocessableError) as exc:
        book_service.create(BOOK | {"author_id": 99})
    assert exc.value.loc == ("body", "authorId") and "add" not in log and "commit" not in log


def test_create_unknown_genre_is_422(book_service):
    with pytest.raises(UnprocessableError) as exc:
        book_service.create(BOOK | {"genre": "cooking"})
    assert exc.value.loc == ("body", "genre")


def test_create_duplicate_isbn_is_409(book_service, books, log):
    put_book(books)
    with pytest.raises(ConflictError):
        book_service.create(dict(BOOK))
    assert "commit" not in log


def test_update_isbn_of_same_book_is_allowed_but_foreign_conflicts(book_service, books):
    put_book(books)
    books.items[2] = NS(id=2, isbn="9780765317483", author_id=1, copies_total=2, on_hand=0, title="Б", genre_links=[])
    book_service.update(1, {"isbn": "9780306406157"})
    with pytest.raises(ConflictError):
        book_service.update(2, {"isbn": "9780306406157"})


def test_update_cannot_shrink_below_issued(book_service, books, log):
    put_book(books).on_hand = 2
    with pytest.raises(UnprocessableError) as exc:
        book_service.update(1, {"copies_total": 1})
    assert exc.value.loc == ("body", "copiesTotal") and "commit" not in log


def test_update_missing_book_is_404(book_service):
    with pytest.raises(NotFoundError):
        book_service.update(5, {"title": "x"})


def test_switch_primary_genre_unsets_old_before_setting_new(book_service, books):
    old = NS(genre_id=1, is_primary=True, genre=NS(id=1, code="fiction"))
    book = put_book(books)
    book.genre_links = [old]
    states = []
    books.flush = lambda: states.append(old.is_primary)  # в момент flush старый основной жанр уже снят
    book_service.update(1, {"genre": "detective"})
    assert states[0] is False
    assert [(link.genre.code, link.is_primary) for link in book.genre_links] == [("fiction", False), ("detective", True)]


def test_delete_book_with_loan_history_is_409(book_service, books, log):
    put_book(books)
    books.loans_for.add(1)
    with pytest.raises(ConflictError):
        book_service.delete(1)
    assert "delete" not in log


def test_delete_book_without_loans(book_service, books, log):
    put_book(books)
    book_service.delete(1)
    assert log == ["delete", "commit"]


def test_delete_author_with_books_is_409_then_ok(books, log):
    authors = FakeAuthors()
    service = AuthorService(authors, books, FakeDb(log))
    put_book(books)
    with pytest.raises(ConflictError):
        service.delete(1)
    del books.items[1]
    service.delete(1)
    assert 1 not in authors.items


# --- выдача книг ---
@pytest.fixture
def loan_env(books, log):
    loans = FakeLoans(log)
    db = FakeDb(log)
    service = LoanService(loans, books, FakeUsers(), db, clock=lambda: T0)
    put_book(books, genre="fiction")
    return service, loans, db


def test_issue_locks_book_before_counting_and_commits(loan_env, log):
    service, loans, db = loan_env
    loan = service.issue(1, 1, 14)
    assert log == ["lock:1", "count", "add_loan", "commit"]
    assert loan.due_at == T0 + timedelta(days=14) and loan.loaned_at == T0 and db.commits == 1


def test_issue_last_copy_second_reader_gets_409(loan_env, books, log):
    service, loans, db = loan_env
    books.items[1].copies_total = 1
    service.issue(1, 1, 7)
    log.clear()
    with pytest.raises(ConflictError, match="Свободных экземпляров нет"):
        service.issue(2, 1, 7)
    assert "add_loan" not in log and "commit" not in log


def test_issue_same_book_to_same_reader_twice_is_409(loan_env):
    service, *_ = loan_env
    service.issue(1, 1, 7)
    with pytest.raises(ConflictError, match="уже выдана"):
        service.issue(1, 1, 7)


def test_issue_unknown_user_or_book_is_404_and_nothing_locked_for_user(loan_env, log):
    service, *_ = loan_env
    with pytest.raises(NotFoundError, match="Пользователь"):
        service.issue(99, 1, 7)
    assert not log
    with pytest.raises(NotFoundError, match="Книга"):
        service.issue(1, 99, 7)


def test_return_then_copy_is_free_again(loan_env, books):
    service, loans, _ = loan_env
    books.items[1].copies_total = 1
    first = service.issue(1, 1, 7)
    service.give_back(first.id)
    assert first.returned_at == T0
    assert service.issue(2, 1, 7).id == 2


def test_return_twice_is_409_and_unknown_is_404(loan_env):
    service, *_ = loan_env
    loan = service.issue(1, 1, 7)
    service.give_back(loan.id)
    with pytest.raises(ConflictError):
        service.give_back(loan.id)
    with pytest.raises(NotFoundError):
        service.give_back(42)
