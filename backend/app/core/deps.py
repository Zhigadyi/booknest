"""Зависимости FastAPI. Авторизация — три отдельные зависимости:
get_current_user  — кто это (токен → пользователь, иначе 401);
require_role      — можно ли роли выполнять операцию (иначе 403);
get_own_loan      — принадлежит ли объект пользователю (чужой объект → 404, а не 403)."""

from collections.abc import Callable, Iterator
from typing import Annotated

from fastapi import Depends, Path, Query, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session, sessionmaker

from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.pagination import DEFAULT_SIZE, MAX_SIZE, Pagination
from app.db.models import Loan, User
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.repositories.genres import GenreRepository
from app.repositories.loans import LoanRepository
from app.repositories.users import UserRepository
from app.services.auth import AuthService
from app.services.authors import AuthorService
from app.services.books import BookService
from app.services.loans import LoanService
from app.services.users import UserService

# auto_error=False: без токена отвечаем сами — 401 в нашем формате {"detail": ...} с заголовком WWW-Authenticate
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)


def pagination_params(
    page: Annotated[int, Query(ge=1, description="Номер страницы, с 1")] = 1,
    size: Annotated[int, Query(ge=1, le=MAX_SIZE, description=f"Размер страницы, до {MAX_SIZE}")] = DEFAULT_SIZE,
) -> Pagination:
    return Pagination(page=page, size=size)


def get_db(request: Request) -> Iterator[Session]:
    """Одна сессия на запрос. Фабрика лежит в app.state (создаётся в create_app), не в глобальной переменной.
    Commit делают сервисы; при исключении откатываем и закрываем сессию."""
    factory: sessionmaker[Session] = request.app.state.session_factory
    with factory() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise


DbDep = Annotated[Session, Depends(get_db)]
PageParams = Annotated[Pagination, Depends(pagination_params)]


def get_book_service(db: DbDep) -> BookService:
    return BookService(BookRepository(db), AuthorRepository(db), GenreRepository(db), db)


def get_author_service(db: DbDep) -> AuthorService:
    return AuthorService(AuthorRepository(db), BookRepository(db), db)


def get_user_service(db: DbDep) -> UserService:
    return UserService(UserRepository(db))


def get_loan_service(db: DbDep) -> LoanService:
    return LoanService(LoanRepository(db), BookRepository(db), UserRepository(db), db)


def get_auth_service(request: Request, db: DbDep) -> AuthService:
    settings = request.app.state.settings
    return AuthService(
        UserRepository(db),
        db,
        settings.secret_key,
        settings.access_token_minutes,
        settings.refresh_token_days,
        request.app.state.limiter,
        request.app.state.ip_limiter,
    )


BookServiceDep = Annotated[BookService, Depends(get_book_service)]
AuthorServiceDep = Annotated[AuthorService, Depends(get_author_service)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
LoanServiceDep = Annotated[LoanService, Depends(get_loan_service)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_current_user(token: Annotated[str | None, Depends(oauth2_scheme)], auth: AuthServiceDep) -> User:
    """Аутентификация: нет токена или он плохой → 401."""
    if not token:
        raise UnauthorizedError("Требуется аутентификация")
    return auth.user_from_access_token(token)


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: str) -> Callable[[User], User]:
    """Авторизация по роли: пользователь есть, но роли не хватает → 403."""

    def dependency(user: CurrentUser) -> User:
        if user.role not in roles:
            raise ForbiddenError("Недостаточно прав для этой операции")
        return user

    return dependency


def get_own_loan(loan_id: Annotated[int, Path(ge=1, description="Идентификатор выдачи")], user: CurrentUser, loans: LoanServiceDep) -> Loan:
    """Проверка владения: чужая выдача для member «не существует» (404), librarian видит все."""
    return loans.get_visible(loan_id, user)


OwnLoan = Annotated[Loan, Depends(get_own_loan)]
