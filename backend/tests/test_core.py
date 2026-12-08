import pytest

from app.core.errors import UnprocessableError
from app.core.pagination import Pagination, paginate
from app.core.sorting import parse_sort

ALLOWED = ("id", "title", "year")


def test_paginate_slices_and_counts():
    items, total = paginate(list(range(25)), Pagination(page=3, size=10))
    assert items == [20, 21, 22, 23, 24] and total == 25


def test_paginate_beyond_last_page_is_empty():
    assert paginate([1, 2], Pagination(page=5, size=10)) == ([], 2)


def test_parse_sort_multi():
    keys = parse_sort("-year,title", ALLOWED)
    assert [(k.field, k.descending) for k in keys] == [("year", True), ("title", False)]


@pytest.mark.parametrize("value", ["price", "year,year", "year,-year", "-", ""])
def test_parse_sort_rejects(value):
    with pytest.raises(UnprocessableError) as exc:
        parse_sort(value, ALLOWED)
    assert exc.value.loc == ("query", "sort")
