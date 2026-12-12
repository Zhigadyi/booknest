from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.core.deps import BookServiceDep, PageParams, require_role
from app.core.errors import CONFLICT, FORBIDDEN, NOT_FOUND, UNAUTHORIZED, UNPROCESSABLE
from app.core.permissions import PERMISSIONS
from app.core.sorting import BOOK_SORT_FIELDS, parse_sort
from app.schemas.book import BookCreate, BookRead, BookUpdate, Genre
from app.schemas.common import Page

router = APIRouter(prefix="/books", tags=["books"])
LibrarianOnly = Depends(require_role(*PERMISSIONS["catalog:write"]))
AUTH_ERRORS = {**UNAUTHORIZED, **FORBIDDEN}
BookId = Annotated[int, Path(ge=1, description="Идентификатор книги")]


@router.get(
    "",
    response_model=Page[BookRead],
    status_code=200,
    summary="Список книг",
    responses=UNPROCESSABLE,
)
def list_books(
    service: BookServiceDep,
    pagination: PageParams,
    q: Annotated[str | None, Query(max_length=100, description="Поиск по названию и автору")] = None,
    genre: Annotated[Genre | None, Query(description="Фильтр по жанру")] = None,
    available_only: Annotated[bool, Query(description="Только книги с доступными экземплярами")] = False,
    sort: Annotated[str, Query(description="Поля через запятую, «-» — по убыванию. Допустимо: " + ", ".join(BOOK_SORT_FIELDS))] = "id",
) -> Page[BookRead]:
    """Список с поиском, фильтрами, сортировкой и пагинацией.

    Коды: 200, 422 (неверные параметры или поле сортировки)."""
    items, total = service.search(q, genre, available_only, parse_sort(sort, BOOK_SORT_FIELDS), pagination.offset, pagination.size)
    return Page.of([BookRead.model_validate(b) for b in items], total, pagination)


@router.post(
    "",
    response_model=BookRead,
    status_code=201,
    summary="Создать книгу",
    dependencies=[LibrarianOnly],
    responses={**CONFLICT, **UNPROCESSABLE, **AUTH_ERRORS},
)
def create_book(body: BookCreate, service: BookServiceDep) -> BookRead:
    """Создаёт книгу.

    Нужна роль librarian (401 без токена, 403 для member).

    Коды: 201; 401; 403; 409 — ISBN уже есть; 422 — поле нарушает ограничения или автора не существует."""
    return BookRead.model_validate(service.create(body.model_dump()))


@router.get("/{book_id}", response_model=BookRead, status_code=200, summary="Книга по id", responses=NOT_FOUND)
def get_book(book_id: BookId, service: BookServiceDep) -> BookRead:
    """Коды: 200, 404 — книги нет."""
    return BookRead.model_validate(service.get(book_id))


@router.patch(
    "/{book_id}",
    response_model=BookRead,
    status_code=200,
    summary="Частично обновить книгу",
    dependencies=[LibrarianOnly],
    responses={**NOT_FOUND, **CONFLICT, **UNPROCESSABLE, **AUTH_ERRORS},
)
def update_book(book_id: BookId, body: BookUpdate, service: BookServiceDep) -> BookRead:
    """Меняются только переданные поля. Коды: 200; 404; 409 — ISBN занят другой книгой; 422."""
    changes = body.model_dump(exclude_unset=True)
    return BookRead.model_validate(service.update(book_id, changes))


@router.delete(
    "/{book_id}",
    status_code=204,
    summary="Удалить книгу",
    dependencies=[LibrarianOnly],
    responses={**NOT_FOUND, **CONFLICT, **AUTH_ERRORS},
)
def delete_book(book_id: BookId, service: BookServiceDep) -> None:
    """Коды: 204 (тела нет); 404 — книги нет; 409 — по книге есть история выдач."""
    service.delete(book_id)
