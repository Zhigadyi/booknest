"""Engine и фабрика сессий создаются в create_app, а не на уровне модуля; одна сессия на запрос (get_db в core/deps.py)."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


def make_engine(url: str, echo: bool = False) -> Engine:
    return create_engine(url, echo=echo, pool_pre_ping=True)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    # expire_on_commit=False: объекты остаются читаемыми после commit (ответ собирается уже после него)
    return sessionmaker(bind=engine, expire_on_commit=False)
