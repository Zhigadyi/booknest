"""Фейковые репозитории с теми же методами, что у настоящих, и учёт вызовов для проверки порядка действий."""

from types import SimpleNamespace as NS


class FakeDb:
    def __init__(self, log: list[str]) -> None:
        self.log = log
        self.commits = 0

    def commit(self) -> None:
        self.commits += 1
        self.log.append("commit")


class FakeBooks:
    def __init__(self, log: list[str]) -> None:
        self.log, self.items, self.loans_for = log, {}, set()
        self.added = []

    def get(self, book_id):
        return self.items.get(book_id)

    def lock(self, book_id):
        self.log.append(f"lock:{book_id}")
        return self.items.get(book_id)

    def isbn_taken(self, isbn, exclude_id=None):
        return any(b.isbn == isbn and b.id != exclude_id for b in self.items.values())

    def add(self, book):
        book.id = len(self.items) + 1
        book.on_hand = 0
        self.items[book.id] = book
        self.added.append(book)
        self.log.append("add")
        return book

    def flush(self):
        self.log.append("flush")

    def has_loans(self, book_id):
        return book_id in self.loans_for

    def delete(self, book):
        self.items.pop(book.id)
        self.log.append("delete")

    def exists_for_author(self, author_id):
        return any(b.author_id == author_id for b in self.items.values())


class FakeAuthors:
    def __init__(self) -> None:
        self.items = {1: NS(id=1, name="Автор Один")}

    def get(self, author_id):
        return self.items.get(author_id)

    def add(self, author):
        author.id = len(self.items) + 1
        self.items[author.id] = author
        return author

    def delete(self, author):
        self.items.pop(author.id)


class FakeGenres:
    def __init__(self) -> None:
        self.items = {c: NS(id=i, code=c) for i, c in enumerate(["fiction", "science_fiction", "detective"], 1)}

    def get_by_code(self, code):
        return self.items.get(code)


class FakeUsers:
    def __init__(self) -> None:
        self.items = {1: NS(id=1), 2: NS(id=2)}

    def get(self, user_id):
        return self.items.get(user_id)


class FakeLoans:
    def __init__(self, log: list[str]) -> None:
        self.log, self.items, self.active = log, {}, {}

    def user_holds(self, user_id, book_id):
        return (user_id, book_id) in {(x.user_id, x.book_id) for x in self.items.values() if x.returned_at is None}

    def count_active(self, book_id):
        self.log.append("count")
        return sum(1 for x in self.items.values() if x.book_id == book_id and x.returned_at is None)

    def add(self, loan):
        loan.id = len(self.items) + 1
        self.items[loan.id] = loan
        self.log.append("add_loan")
        return loan

    def get(self, loan_id):
        return self.items.get(loan_id)
