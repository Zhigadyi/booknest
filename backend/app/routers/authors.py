from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.core.deps import PageParams, StoreDep
from app.core.errors import CONFLICT, NOT_FOUND, UNPROCESSABLE
from app.core.pagination import paginate
from app.core.sorting import parse_sort
from app.repositories.authors import SORT_FIELDS
from app.repositories.books import SORT_FIELDS as BOOK_SORT_FIELDS
from app.schemas.author import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.book import BookRead
from app.schemas.common import Page

router = APIRouter(prefix="/authors", tags=["authors"])
AuthorId = Annotated[int, Path(ge=1, description="Идентификатор автора")]


@router.get("", response_model=Page[AuthorRead], status_code=200, summary="Список авторов", responses=UNPROCESSABLE)
def list_authors(
    store: StoreDep,
    pagination: PageParams,
    q: Annotated[str | None, Query(max_length=100, description="Поиск по имени")] = None,
    sort: Annotated[str, Query(description="Допустимо: " + ", ".join(SORT_FIELDS))] = "id",
) -> Page[AuthorRead]:
    """Коды: 200, 422."""
    items, total = paginate(store.authors.list(q, parse_sort(sort, SORT_FIELDS)), pagination)
    return Page.of([AuthorRead.model_validate(a) for a in items], total, pagination)


@router.post("", response_model=AuthorRead, status_code=201, summary="Создать автора", responses=UNPROCESSABLE)
def create_author(body: AuthorCreate, store: StoreDep) -> AuthorRead:
    """Коды: 201, 422."""
    return AuthorRead.model_validate(store.authors.create(body.model_dump()))


@router.get("/{author_id}", response_model=AuthorRead, status_code=200, summary="Автор по id", responses=NOT_FOUND)
def get_author(author_id: AuthorId, store: StoreDep) -> AuthorRead:
    """Коды: 200, 404."""
    return AuthorRead.model_validate(store.authors.get(author_id))


@router.patch(
    "/{author_id}",
    response_model=AuthorRead,
    status_code=200,
    summary="Частично обновить автора",
    responses={**NOT_FOUND, **UNPROCESSABLE},
)
def update_author(author_id: AuthorId, body: AuthorUpdate, store: StoreDep) -> AuthorRead:
    """Коды: 200, 404, 422."""
    return AuthorRead.model_validate(store.authors.update(author_id, body.model_dump(exclude_unset=True)))


@router.delete("/{author_id}", status_code=204, summary="Удалить автора", responses={**NOT_FOUND, **CONFLICT})
def delete_author(author_id: AuthorId, store: StoreDep) -> None:
    """Коды: 204; 404; 409 — у автора есть книги."""
    store.authors.delete(author_id)


@router.get(
    "/{author_id}/books",
    response_model=Page[BookRead],
    status_code=200,
    summary="Книги автора",
    responses={**NOT_FOUND, **UNPROCESSABLE},
)
def list_author_books(
    author_id: AuthorId,
    store: StoreDep,
    pagination: PageParams,
    sort: Annotated[str, Query(description="Допустимо: " + ", ".join(BOOK_SORT_FIELDS))] = "id",
) -> Page[BookRead]:
    """Коды: 200, 404 — автора нет, 422."""
    store.authors.get(author_id)  # 404, если автора нет
    found = store.books.list(author_id=author_id, sort=parse_sort(sort, BOOK_SORT_FIELDS))
    items, total = paginate(found, pagination)
    return Page.of([BookRead.model_validate(b) for b in items], total, pagination)
