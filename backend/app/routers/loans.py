from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.core.deps import LoanServiceDep, PageParams
from app.core.errors import CONFLICT, NOT_FOUND, UNPROCESSABLE
from app.schemas.common import Page
from app.schemas.loan import LoanCreate, LoanRead, LoanStatus, LoanUpdate

router = APIRouter(prefix="/loans", tags=["loans"])
LoanId = Annotated[int, Path(ge=1, description="Идентификатор выдачи")]


@router.get("", response_model=Page[LoanRead], status_code=200, summary="Список выдач", responses=UNPROCESSABLE)
def list_loans(
    service: LoanServiceDep,
    pagination: PageParams,
    status: Annotated[LoanStatus | None, Query(description="active — на руках в срок, overdue — просрочены")] = None,
    user_id: Annotated[int | None, Query(ge=1, description="Выдачи одного читателя")] = None,
) -> Page[LoanRead]:
    """Коды: 200, 422."""
    items, total = service.list(status, user_id, pagination.offset, pagination.size)
    return Page.of([LoanRead.model_validate(x) for x in items], total, pagination)


@router.post(
    "",
    response_model=LoanRead,
    status_code=201,
    summary="Выдать книгу",
    responses={**NOT_FOUND, **CONFLICT, **UNPROCESSABLE},
)
def issue_loan(body: LoanCreate, service: LoanServiceDep) -> LoanRead:
    """Выдача в одной транзакции с блокировкой книги.

    Коды: 201; 404 — нет читателя или книги; 409 — свободных экземпляров нет или книга уже у этого читателя; 422."""
    return LoanRead.model_validate(service.issue(body.user_id, body.book_id, body.days))


@router.get("/{loan_id}", response_model=LoanRead, status_code=200, summary="Выдача по id", responses=NOT_FOUND)
def get_loan(loan_id: LoanId, service: LoanServiceDep) -> LoanRead:
    """Коды: 200, 404."""
    return LoanRead.model_validate(service.get(loan_id))


@router.patch(
    "/{loan_id}",
    response_model=LoanRead,
    status_code=200,
    summary="Вернуть книгу",
    responses={**NOT_FOUND, **CONFLICT, **UNPROCESSABLE},
)
def return_loan(loan_id: LoanId, body: LoanUpdate, service: LoanServiceDep) -> LoanRead:
    """Тело `{"returned": true}`. Коды: 200; 404; 409 — уже возвращена; 422."""
    return LoanRead.model_validate(service.give_back(loan_id))
