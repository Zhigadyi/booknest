from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Genre


class GenreRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_code(self, code: str) -> Genre | None:
        return self.db.scalar(select(Genre).where(Genre.code == code))
