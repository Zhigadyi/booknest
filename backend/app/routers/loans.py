from typing import Annotated

from fastapi import APIRouter, Query

from app.core.deps import CurrentUser, LoanServiceDep, OwnLoan, PageParams
from app.core.errors import CONFLICT, FORBIDDEN, NOT_FOUND, UNAUTHORIZED, UNPROCESSABLE
from app.schemas.common import Page
from app.schemas.loan import LoanCreate, LoanRead, LoanStatus, LoanUpdate

router = APIRouter(prefix="/loans", tags=["loans"])


@router.get("", response_model=Page[LoanRead], status_code=200, summary="Список выдач", responses={**UNAUTHORIZED, **UNPROCESSABLE})
def list_loans(
    user: CurrentUser,
    service: LoanServiceDep,
    pagination: PageParams,
    status: Annotated[LoanStatus | None, Query(description="active — на руках в срок, overdue — просрочены")] = None,
    user_id: Annotated[int | None, Query(ge=1, description="Только для librarian: выдачи одного читателя")] = None,
) -> Page[LoanRead]:
    """member видит только свои выдачи, librarian — все. Коды: 200; 401; 422."""
    items, total = service.list_for(user, status, user_id, pagination.offset, pagination.size)
    return Page.of([LoanRead.model_validate(x) for x in items], total, pagination)


@router.post(
    "",
    response_model=LoanRead,
    status_code=201,
    summary="Выдать книгу",
    responses={**UNAUTHORIZED, **FORBIDDEN, **NOT_FOUND, **CONFLICT, **UNPROCESSABLE},
)
def issue_loan(body: LoanCreate, user: CurrentUser, service: LoanServiceDep) -> LoanRead:
    """member берёт книгу себе (userId не нужен), librarian оформляет выдачу читателю (userId обязателен).

    Выдача — одна транзакция с блокировкой книги. Коды: 201; 401; 403 — member указал чужого читателя;
    404 — нет читателя или книги; 409 — свободных экземпляров нет или книга уже у читателя; 422."""
    return LoanRead.model_validate(service.issue_for(user, body.user_id, body.book_id, body.days))


@router.get("/{loan_id}", response_model=LoanRead, status_code=200, summary="Выдача по id", responses={**UNAUTHORIZED, **NOT_FOUND})
def get_loan(loan: OwnLoan) -> LoanRead:
    """Чужая выдача для member — 404 (не 403). Коды: 200; 401; 404."""
    return LoanRead.model_validate(loan)


@router.patch(
    "/{loan_id}",
    response_model=LoanRead,
    status_code=200,
    summary="Вернуть книгу",
    responses={**UNAUTHORIZED, **NOT_FOUND, **CONFLICT, **UNPROCESSABLE},
)
def return_loan(loan: OwnLoan, body: LoanUpdate, service: LoanServiceDep) -> LoanRead:
    """Тело `{"returned": true}`. Чужую выдачу member вернуть не может (404). Коды: 200; 401; 404; 409 — уже возвращена; 422."""
    return LoanRead.model_validate(service.give_back(loan.id))
