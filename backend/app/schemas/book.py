"""Схемы книги. Три роли вместо одной:
Create — что клиент обязан прислать; Update — что можно менять частично;
Read   — что мы готовы показать (без служебных полей хранилища)."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, ConfigDict, Field, JsonValue, model_validator

from app.schemas.common import ApiModel
from app.schemas.validators import validate_isbn13, validate_not_future_year

Genre = Literal["fiction", "science_fiction", "detective", "poetry", "science"]

Title = Annotated[str, Field(min_length=1, max_length=200)]
Isbn = Annotated[str, AfterValidator(validate_isbn13)]
Year = Annotated[int, Field(ge=1450), AfterValidator(validate_not_future_year)]
Pages = Annotated[int, Field(ge=1, le=10000)]
CopiesTotal = Annotated[int, Field(ge=1, le=1000)]
CopiesAvailable = Annotated[int, Field(ge=0)]
Description = Annotated[str, Field(max_length=2000)]

_EXAMPLE: dict[str, JsonValue] = {
    "title": "Дюна",
    "authorId": 1,
    "isbn": "978-0-306-40615-7",
    "year": 1965,
    "genre": "science_fiction",
    "pages": 612,
    "copiesTotal": 3,
    "copiesAvailable": 2,
    "description": "Эпическая сага о планете Арракис.",
}


class BookCreate(ApiModel):
    title: Title
    author_id: Annotated[int, Field(ge=1)]
    isbn: Isbn
    year: Year
    genre: Genre
    pages: Pages
    copies_total: CopiesTotal
    copies_available: CopiesAvailable
    description: Description = ""

    @model_validator(mode="after")
    def check_copies(self) -> "BookCreate":
        if self.copies_available > self.copies_total:
            raise ValueError("Доступных экземпляров не может быть больше, чем всего")
        return self

    model_config = ConfigDict(json_schema_extra={"examples": [_EXAMPLE]})


class BookUpdate(ApiModel):
    """PATCH: все поля необязательны, применяются только переданные. null запрещён для любого поля."""

    title: Title | None = None
    author_id: Annotated[int, Field(ge=1)] | None = None
    isbn: Isbn | None = None
    year: Year | None = None
    genre: Genre | None = None
    pages: Pages | None = None
    copies_total: CopiesTotal | None = None
    copies_available: CopiesAvailable | None = None
    description: Description | None = None

    @model_validator(mode="after")
    def check_patch(self) -> "BookUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте хотя бы одно поле для обновления")
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"Поле {field} не может быть null")
        if self.copies_total is not None and self.copies_available is not None and self.copies_available > self.copies_total:
            raise ValueError("Доступных экземпляров не может быть больше, чем всего")
        return self

    model_config = ConfigDict(json_schema_extra={"examples": [{"copiesAvailable": 1}]})


class BookRead(ApiModel):
    id: int
    title: str
    author_id: int
    isbn: str
    year: int
    genre: Genre
    pages: int
    copies_total: int
    copies_available: int
    description: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{**_EXAMPLE, "id": 1, "isbn": "9780306406157", "createdAt": "2026-12-08T10:00:00Z"}]},
    )
