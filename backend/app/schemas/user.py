import re
from typing import Annotated

from pydantic import AfterValidator, ConfigDict, Field

from app.schemas.common import ApiModel
from app.schemas.datetime_types import UtcDateTime

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(value: str) -> str:
    if not _EMAIL.match(value):
        raise ValueError("Некорректный e-mail")
    return value


Email = Annotated[str, Field(max_length=254), AfterValidator(validate_email)]


class UserCreate(ApiModel):
    email: Email
    full_name: Annotated[str, Field(min_length=2, max_length=120)]

    model_config = ConfigDict(json_schema_extra={"examples": [{"email": "reader@example.com", "fullName": "Мария Читателева"}]})


class UserRead(ApiModel):
    id: int
    email: str
    full_name: str
    created_at: UtcDateTime

    model_config = ConfigDict(from_attributes=True)
