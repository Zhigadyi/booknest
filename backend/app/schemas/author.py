"""Схемы автора. Три роли: Create (вход), Update (частичный вход), Read (выход)."""

from typing import Annotated

from pydantic import AfterValidator, ConfigDict, Field, model_validator

from app.schemas.common import ApiModel
from app.schemas.validators import validate_person_name

PersonName = Annotated[str, Field(min_length=2, max_length=120), AfterValidator(validate_person_name)]
BirthYear = Annotated[int, Field(ge=1, le=2100, description="Год рождения")]
Country = Annotated[str, Field(min_length=2, max_length=60)]
Bio = Annotated[str, Field(max_length=2000)]


class AuthorCreate(ApiModel):
    name: PersonName
    birth_year: BirthYear | None = None
    country: Country | None = None
    bio: Bio = ""

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"name": "Фрэнк Герберт", "birthYear": 1920, "country": "США", "bio": "Автор «Дюны»."}]}
    )


class AuthorUpdate(ApiModel):
    """PATCH: можно передать любое подмножество полей; birthYear и country допускают null (очистка)."""

    name: PersonName | None = None
    birth_year: BirthYear | None = None
    country: Country | None = None
    bio: Bio | None = None

    @model_validator(mode="after")
    def check_patch(self) -> "AuthorUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте хотя бы одно поле для обновления")
        for field in ("name", "bio"):  # эти поля нельзя обнулить
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"Поле {field} не может быть null")
        return self

    model_config = ConfigDict(json_schema_extra={"examples": [{"country": "Нидерланды"}]})


class AuthorRead(ApiModel):
    id: int
    name: str
    birth_year: int | None
    country: str | None
    bio: str

    model_config = ConfigDict(from_attributes=True)
