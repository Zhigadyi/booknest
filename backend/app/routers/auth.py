from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import AuthServiceDep, CurrentUser
from app.core.errors import CONFLICT, UNAUTHORIZED, UNPROCESSABLE
from app.schemas.auth import AccessTokenResponse, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])
TOO_MANY: dict[int | str, dict[str, Any]] = {429: {"description": "Слишком много неудачных попыток входа (заголовок Retry-After)"}}


@router.post("/register", response_model=UserRead, status_code=201, summary="Регистрация", responses={**CONFLICT, **UNPROCESSABLE})
def register(body: RegisterRequest, service: AuthServiceDep) -> UserRead:
    """Создаёт читателя (роль member). Пароль: от 8 символов, буквы и цифры.

    Коды: 201; 409 — e-mail занят; 422 — слабый пароль или неверные поля."""
    return UserRead.model_validate(service.register(body.email, body.full_name, body.password))


@router.post(
    "/token",
    response_model=TokenResponse,
    status_code=200,
    summary="Вход (OAuth2 password flow)",
    responses={**UNAUTHORIZED, **TOO_MANY},
)
def login(request: Request, form: Annotated[OAuth2PasswordRequestForm, Depends()], service: AuthServiceDep) -> TokenResponse:
    """Форма `username` (e-mail) + `password`. Выдаёт access- и refresh-токен.

    Коды: 200; 401 — одно и то же сообщение при любой неудаче; 429 — слишком много попыток."""
    client = request.client.host if request.client else "unknown"
    access, refresh = service.login(form.username, form.password, client)
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=AccessTokenResponse, status_code=200, summary="Обновить access-токен", responses=UNAUTHORIZED)
def refresh(body: RefreshRequest, service: AuthServiceDep) -> AccessTokenResponse:
    """По действующему refresh-токену выдаёт новый access-токен. Коды: 200; 401."""
    return AccessTokenResponse(access_token=service.refresh(body.refresh_token))


@router.get("/me", response_model=UserRead, status_code=200, summary="Текущий пользователь", responses=UNAUTHORIZED)
def me(user: CurrentUser) -> UserRead:
    """Данные пользователя без служебных полей (хеш пароля в схеме отсутствует). Коды: 200; 401."""
    return UserRead.model_validate(user)
