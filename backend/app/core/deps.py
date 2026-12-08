"""Зависимости FastAPI. pagination_params переиспользуется в списках книг и книг автора (и авторов)."""

from typing import Annotated

from fastapi import Depends, Query, Request

from app.core.pagination import DEFAULT_SIZE, MAX_SIZE, Pagination
from app.repositories.store import Store


def pagination_params(
    page: Annotated[int, Query(ge=1, description="Номер страницы, с 1")] = 1,
    size: Annotated[int, Query(ge=1, le=MAX_SIZE, description=f"Размер страницы, до {MAX_SIZE}")] = DEFAULT_SIZE,
) -> Pagination:
    return Pagination(page=page, size=size)


def get_store(request: Request) -> Store:
    """Хранилище лежит в app.state: тест создаёт приложение с чистым Store, глобальных переменных нет."""
    store: Store = request.app.state.store
    return store


PageParams = Annotated[Pagination, Depends(pagination_params)]
StoreDep = Annotated[Store, Depends(get_store)]
