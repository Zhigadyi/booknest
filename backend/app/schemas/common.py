"""Общие части схем: базовая модель с camelCase-алиасами и конверт страницы."""

from typing import Annotated, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.core.pagination import Pagination

T = TypeVar("T")


class ApiModel(BaseModel):
    """На проводе поля называются camelCase (как в клиенте), в Python — snake_case."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, str_strip_whitespace=True)


class Page(ApiModel, Generic[T]):
    """Конверт списка: {items, total, page, size}."""

    items: list[T]
    total: Annotated[int, Field(ge=0, description="Всего записей по фильтру (до разбиения на страницы)")]
    page: Annotated[int, Field(ge=1)]
    size: Annotated[int, Field(ge=1)]

    @classmethod
    def of(cls, items: list[T], total: int, pagination: Pagination) -> "Page[T]":
        return cls(items=items, total=total, page=pagination.page, size=pagination.size)


class HealthRead(ApiModel):
    status: str = Field(examples=["ok"])
    version: str = Field(examples=["0.7.0"])
