import re
from typing import Annotated, Literal

from pydantic import AfterValidator, ConfigDict, Field

from app.schemas.common import ApiModel
from app.schemas.datetime_types import UtcDateTime

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(value: str) -> str:
    if not _EMAIL.match(value):
        raise ValueError("Некорректный e-mail")
    return value


Email = Annotated[str, Field(max_length=254), AfterValidator(validate_email)]


class UserRead(ApiModel):
    """Публичное представление пользователя. Секретов и служебных полей здесь нет — отдавать нечем (схема их просто не объявляет)."""

    id: int
    email: str
    full_name: str
    role: Literal["member", "librarian"]
    created_at: UtcDateTime

    model_config = ConfigDict(from_attributes=True)
