import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.schemas.common import ApiModel
from app.schemas.user import Email


def validate_password(value: str) -> str:
    """Минимум 8 символов, обязательны буква и цифра. Максимум 72 байта: bcrypt молча обрезает хвост длиннее."""
    if len(value) < 8:
        raise ValueError("Пароль: минимум 8 символов")
    if len(value.encode()) > 72:
        raise ValueError("Пароль: не длиннее 72 байт")
    if not re.search(r"[^\W\d_]", value) or not re.search(r"\d", value):
        raise ValueError("Пароль должен содержать буквы и цифры")
    return value


Password = Annotated[str, AfterValidator(validate_password)]


class RegisterRequest(ApiModel):
    """Роли в запросе нет намеренно: самостоятельно можно стать только member (защита от mass assignment)."""

    email: Email
    full_name: Annotated[str, Field(min_length=2, max_length=120)]
    password: Password

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"email": "reader@example.com", "fullName": "Мария Читателева", "password": "Книга2026"}]}
    )


class TokenResponse(BaseModel):
    """Формат OAuth2: поля в snake_case — их ждут стандартные клиенты и кнопка Authorize в Swagger."""

    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
