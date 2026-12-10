from typing import Annotated

from fastapi import APIRouter, Path

from app.core.deps import PageParams, UserServiceDep
from app.core.errors import CONFLICT, NOT_FOUND, UNPROCESSABLE
from app.schemas.common import Page
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])
UserId = Annotated[int, Path(ge=1, description="Идентификатор пользователя")]


@router.get("", response_model=Page[UserRead], status_code=200, summary="Список читателей", responses=UNPROCESSABLE)
def list_users(service: UserServiceDep, pagination: PageParams) -> Page[UserRead]:
    """Коды: 200, 422."""
    items, total = service.list(pagination.offset, pagination.size)
    return Page.of([UserRead.model_validate(u) for u in items], total, pagination)


@router.post("", response_model=UserRead, status_code=201, summary="Создать читателя", responses={**CONFLICT, **UNPROCESSABLE})
def create_user(body: UserCreate, service: UserServiceDep) -> UserRead:
    """Коды: 201; 409 — e-mail занят (без учёта регистра); 422."""
    return UserRead.model_validate(service.create(body.model_dump()))


@router.get("/{user_id}", response_model=UserRead, status_code=200, summary="Читатель по id", responses=NOT_FOUND)
def get_user(user_id: UserId, service: UserServiceDep) -> UserRead:
    """Коды: 200, 404."""
    return UserRead.model_validate(service.get(user_id))
