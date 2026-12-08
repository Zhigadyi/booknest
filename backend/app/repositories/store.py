"""Store — набор репозиториев. Создаётся в create_app и хранится в app.state (а не в глобальной переменной),
поэтому тест может подставить чистое хранилище."""

from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.repositories.seed import seed


class Store:
    def __init__(self, with_demo_data: bool = False) -> None:
        self.authors = AuthorRepository()
        self.books = BookRepository(self.authors)
        self.authors.bind_books_check(self.books.has_books_of)
        if with_demo_data:
            seed(self)
