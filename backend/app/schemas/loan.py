from typing import Annotated, Literal

from pydantic import ConfigDict, Field

from app.schemas.common import ApiModel
from app.schemas.datetime_types import UtcDateTime

LoanStatus = Literal["active", "overdue", "returned"]


class LoanCreate(ApiModel):
    user_id: Annotated[int, Field(ge=1)]
    book_id: Annotated[int, Field(ge=1)]
    days: Annotated[int, Field(ge=1, le=60, description="На сколько дней выдаётся книга")] = 14

    model_config = ConfigDict(json_schema_extra={"examples": [{"userId": 1, "bookId": 1, "days": 14}]})


class LoanUpdate(ApiModel):
    """PATCH выдачи: единственное изменение — возврат книги."""

    returned: Literal[True] = Field(description="Только true: отметить книгу возвращённой")


class LoanRead(ApiModel):
    id: int
    book_id: int
    user_id: int
    loaned_at: UtcDateTime
    due_at: UtcDateTime
    returned_at: UtcDateTime | None
    status: LoanStatus

    model_config = ConfigDict(from_attributes=True)
