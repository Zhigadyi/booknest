from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.core.deps import AuthorServiceDep, BookServiceDep, PageParams, require_role
from app.core.errors import CONFLICT, FORBIDDEN, NOT_FOUND, UNAUTHORIZED, UNPROCESSABLE
from app.core.permissions import PERMISSIONS
from app.core.sorting import AUTHOR_SORT_FIELDS, BOOK_SORT_FIELDS, parse_sort
from app.schemas.author import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.book import BookRead
from app.schemas.common import Page

router = APIRouter(prefix="/authors", tags=["authors"])
LibrarianOnly = Depends(require_role(*PERMISSIONS["catalog:write"]))
AUTH_ERRORS = {**UNAUTHORIZED, **FORBIDDEN}
AuthorId = Annotated[int, Path(ge=1, description="Идентификатор автора")]


@router.get("", response_model=Page[AuthorRead], status_code=200, summary="Список авторов", responses=UNPROCESSABLE)
def list_authors(
    service: AuthorServiceDep,
    pagination: PageParams,
    q: Annotated[str | None, Query(max_length=100, description="Поиск по имени")] = None,
    sort: Annotated[str, Query(description="Допустимо: " + ", ".join(AUTHOR_SORT_FIELDS))] = "id",
) -> Page[AuthorRead]:
    """Коды: 200, 422."""
    items, total = service.list(q, parse_sort(sort, AUTHOR_SORT_FIELDS), pagination.offset, pagination.size)
    return Page.of([AuthorRead.model_validate(a) for a in items], total, pagination)


@router.post(
    "",
    response_model=AuthorRead,
    status_code=201,
    summary="Создать автора",
    dependencies=[LibrarianOnly],
    responses={**UNPROCESSABLE, **AUTH_ERRORS},
)
def create_author(body: AuthorCreate, service: AuthorServiceDep) -> AuthorRead:
    """Коды: 201, 422."""
    return AuthorRead.model_validate(service.create(body.model_dump()))


@router.get("/{author_id}", response_model=AuthorRead, status_code=200, summary="Автор по id", responses=NOT_FOUND)
def get_author(author_id: AuthorId, service: AuthorServiceDep) -> AuthorRead:
    """Коды: 200, 404."""
    return AuthorRead.model_validate(service.get(author_id))


@router.patch(
    "/{author_id}",
    response_model=AuthorRead,
    status_code=200,
    summary="Частично обновить автора",
    dependencies=[LibrarianOnly],
    responses={**NOT_FOUND, **UNPROCESSABLE, **AUTH_ERRORS},
)
def update_author(author_id: AuthorId, body: AuthorUpdate, service: AuthorServiceDep) -> AuthorRead:
    """Коды: 200, 404, 422."""
    return AuthorRead.model_validate(service.update(author_id, body.model_dump(exclude_unset=True)))


@router.delete(
    "/{author_id}",
    status_code=204,
    summary="Удалить автора",
    dependencies=[LibrarianOnly],
    responses={**NOT_FOUND, **CONFLICT, **AUTH_ERRORS},
)
def delete_author(author_id: AuthorId, service: AuthorServiceDep) -> None:
    """Коды: 204; 404; 409 — у автора есть книги."""
    service.delete(author_id)


@router.get(
    "/{author_id}/books",
    response_model=Page[BookRead],
    status_code=200,
    summary="Книги автора",
    responses={**NOT_FOUND, **UNPROCESSABLE},
)
def list_author_books(
    author_id: AuthorId,
    service: BookServiceDep,
    pagination: PageParams,
    sort: Annotated[str, Query(description="Допустимо: " + ", ".join(BOOK_SORT_FIELDS))] = "id",
) -> Page[BookRead]:
    """Коды: 200, 404 — автора нет, 422."""
    items, total = service.list_of_author(author_id, parse_sort(sort, BOOK_SORT_FIELDS), pagination.offset, pagination.size)
    return Page.of([BookRead.model_validate(b) for b in items], total, pagination)
