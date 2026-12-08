import pytest

from app.core.errors import ConflictError, NotFoundError, UnprocessableError
from app.core.sorting import parse_sort
from app.repositories.books import SORT_FIELDS
from tests.helpers import book_data


def test_seed_counts(seeded):
    assert len(seeded.books.list()) == 3 and len(seeded.authors.list(None, [])) == 3


def test_create_and_get_returns_copies(seeded):
    created = seeded.books.create(book_data(isbn="9781402894626"))
    created.title = "изменено снаружи"
    assert seeded.books.get(created.id).title == "Тест"


def test_duplicate_isbn_conflicts(seeded):
    with pytest.raises(ConflictError):
        seeded.books.create(book_data())  # 9780306406157 уже занят «Дюной»


def test_unknown_author_is_422(seeded):
    with pytest.raises(UnprocessableError) as exc:
        seeded.books.create(book_data(author_id=99, isbn="9781402894626"))
    assert exc.value.loc == ("body", "authorId")


def test_partial_update_changes_only_given_fields(seeded):
    before = seeded.books.get(1)
    after = seeded.books.update(1, {"copies_available": 0})
    assert after.copies_available == 0 and after.title == before.title and after.isbn == before.isbn


def test_update_checks_copies_invariant_on_merged_record(seeded):
    with pytest.raises(UnprocessableError):
        seeded.books.update(1, {"copies_total": 1})  # available=2 > total=1


def test_update_same_isbn_on_itself_is_ok_but_foreign_conflicts(seeded):
    assert seeded.books.update(1, {"isbn": "9780306406157"}).id == 1
    with pytest.raises(ConflictError):
        seeded.books.update(2, {"isbn": "9780306406157"})


def test_delete_and_404(seeded):
    seeded.books.delete(1)
    for call in (lambda: seeded.books.get(1), lambda: seeded.books.delete(1), lambda: seeded.books.update(1, {})):
        with pytest.raises(NotFoundError):
            call()


def test_filters(seeded):
    assert [b.id for b in seeded.books.list(genre="detective")] == [3]
    assert [b.id for b in seeded.books.list(available_only=True)] == [1, 3]
    assert [b.id for b in seeded.books.list(q="герберт")] == [1]  # поиск и по автору
    assert [b.id for b in seeded.books.list(q="ПИКНИК")] == [2]


def test_multi_sort(seeded):
    ids = [b.id for b in seeded.books.list(sort=parse_sort("-year,title", SORT_FIELDS))]
    assert ids == [2, 1, 3]


def test_author_with_books_cannot_be_deleted_then_can(seeded):
    with pytest.raises(ConflictError):
        seeded.authors.delete(1)
    seeded.books.delete(1)
    seeded.authors.delete(1)
    with pytest.raises(NotFoundError):
        seeded.authors.get(1)


def test_ids_not_reused(store):
    store.authors.create({"name": "Иван Иванов"})
    store.authors.delete(1)
    assert store.authors.create({"name": "Пётр Петров"}).id == 2


def test_stores_are_isolated():
    from app.repositories.store import Store

    a, b = Store(), Store()
    a.authors.create({"name": "Иван Иванов"})
    assert b.authors.list(None, []) == []


def test_author_sort_none_last(store):
    store.authors.create({"name": "Аа Аа", "birth_year": 1900})
    store.authors.create({"name": "Бб Бб"})
    store.authors.create({"name": "Вв Вв", "birth_year": 1800})
    assert [a.id for a in store.authors.list(None, parse_sort("birth_year", ("birth_year",)))] == [3, 1, 2]
