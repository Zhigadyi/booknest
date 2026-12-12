from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.core.deps import CurrentUser, PageParams, UserServiceDep, require_role
from app.core.errors import FORBIDDEN, NOT_FOUND, UNAUTHORIZED, UNPROCESSABLE
from app.core.permissions import PERMISSIONS
from app.schemas.common import Page
from app.schemas.user import UserRead

router = APIRouter(prefix="/users", tags=["users"])
UserId = Annotated[int, Path(ge=1, description="Идентификатор пользователя")]


@router.get(
    "",
    response_model=Page[UserRead],
    status_code=200,
    summary="Список читателей (librarian)",
    dependencies=[Depends(require_role(*PERMISSIONS["users:list"]))],
    responses={**UNAUTHORIZED, **FORBIDDEN, **UNPROCESSABLE},
)
def list_users(service: UserServiceDep, pagination: PageParams) -> Page[UserRead]:
    """Коды: 200; 401; 403 — не librarian; 422."""
    items, total = service.list(pagination.offset, pagination.size)
    return Page.of([UserRead.model_validate(u) for u in items], total, pagination)


@router.get("/{user_id}", response_model=UserRead, status_code=200, summary="Пользователь по id", responses={**UNAUTHORIZED, **NOT_FOUND})
def get_user(user_id: UserId, actor: CurrentUser, service: UserServiceDep) -> UserRead:
    """Свой профиль — любому, чужой — только librarian; для остальных чужой пользователь даёт 404. Коды: 200; 401; 404."""
    return UserRead.model_validate(service.get_visible(user_id, actor))
