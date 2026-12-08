from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.core.deps import PageParams, StoreDep
from app.core.errors import CONFLICT, NOT_FOUND, UNPROCESSABLE
from app.core.pagination import paginate
from app.core.sorting import parse_sort
from app.repositories.books import SORT_FIELDS
from app.schemas.book import BookCreate, BookRead, BookUpdate, Genre
from app.schemas.common import Page

router = APIRouter(prefix="/books", tags=["books"])
BookId = Annotated[int, Path(ge=1, description="Идентификатор книги")]


@router.get(
    "",
    response_model=Page[BookRead],
    status_code=200,
    summary="Список книг",
    responses=UNPROCESSABLE,
)
def list_books(
    store: StoreDep,
    pagination: PageParams,
    q: Annotated[str | None, Query(max_length=100, description="Поиск по названию и автору")] = None,
    genre: Annotated[Genre | None, Query(description="Фильтр по жанру")] = None,
    available_only: Annotated[bool, Query(description="Только книги с доступными экземплярами")] = False,
    sort: Annotated[str, Query(description="Поля через запятую, «-» — по убыванию. Допустимо: " + ", ".join(SORT_FIELDS))] = "id",
) -> Page[BookRead]:
    """Список с поиском, фильтрами, сортировкой и пагинацией.

    Коды: 200, 422 (неверные параметры или поле сортировки)."""
    found = store.books.list(q, genre, available_only, None, parse_sort(sort, SORT_FIELDS))
    items, total = paginate(found, pagination)
    return Page.of([BookRead.model_validate(b) for b in items], total, pagination)


@router.post(
    "",
    response_model=BookRead,
    status_code=201,
    summary="Создать книгу",
    responses={**CONFLICT, **UNPROCESSABLE},
)
def create_book(body: BookCreate, store: StoreDep) -> BookRead:
    """Создаёт книгу.

    Коды: 201; 409 — ISBN уже есть; 422 — поле нарушает ограничения или автора не существует."""
    return BookRead.model_validate(store.books.create(body.model_dump()))


@router.get("/{book_id}", response_model=BookRead, status_code=200, summary="Книга по id", responses=NOT_FOUND)
def get_book(book_id: BookId, store: StoreDep) -> BookRead:
    """Коды: 200, 404 — книги нет."""
    return BookRead.model_validate(store.books.get(book_id))


@router.patch(
    "/{book_id}",
    response_model=BookRead,
    status_code=200,
    summary="Частично обновить книгу",
    responses={**NOT_FOUND, **CONFLICT, **UNPROCESSABLE},
)
def update_book(book_id: BookId, body: BookUpdate, store: StoreDep) -> BookRead:
    """Меняются только переданные поля. Коды: 200; 404; 409 — ISBN занят другой книгой; 422."""
    changes = body.model_dump(exclude_unset=True)
    return BookRead.model_validate(store.books.update(book_id, changes))


@router.delete("/{book_id}", status_code=204, summary="Удалить книгу", responses=NOT_FOUND)
def delete_book(book_id: BookId, store: StoreDep) -> None:
    """Коды: 204 (тела нет), 404 — книги нет."""
    store.books.delete(book_id)
