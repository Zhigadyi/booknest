"""Зависимости FastAPI: сессия БД (одна на запрос), сервисы, пагинация."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Query, Request
from sqlalchemy.orm import Session, sessionmaker

from app.core.pagination import DEFAULT_SIZE, MAX_SIZE, Pagination
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.repositories.genres import GenreRepository
from app.repositories.loans import LoanRepository
from app.repositories.users import UserRepository
from app.services.authors import AuthorService
from app.services.books import BookService
from app.services.loans import LoanService
from app.services.users import UserService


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
    return UserService(UserRepository(db), db)


def get_loan_service(db: DbDep) -> LoanService:
    return LoanService(LoanRepository(db), BookRepository(db), UserRepository(db), db)


BookServiceDep = Annotated[BookService, Depends(get_book_service)]
AuthorServiceDep = Annotated[AuthorService, Depends(get_author_service)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
LoanServiceDep = Annotated[LoanService, Depends(get_loan_service)]
