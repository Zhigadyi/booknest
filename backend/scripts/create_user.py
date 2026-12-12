"""Создание пользователя из командной строки (так заводят librarian — через API это сделать нельзя).
Пароль запрашивается интерактивно и в историю командной строки не попадает.
Использование: python scripts/create_user.py EMAIL "Полное имя" [--role librarian|member]"""

import argparse
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import get_settings  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.db.models import User  # noqa: E402
from app.db.session import make_engine, make_session_factory  # noqa: E402
from app.schemas.auth import validate_password  # noqa: E402
from app.schemas.user import validate_email  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("email")
    parser.add_argument("full_name")
    parser.add_argument("--role", choices=["member", "librarian"], default="librarian")
    args = parser.parse_args()
    password = validate_password(getpass.getpass("Пароль: "))
    if getpass.getpass("Повторите пароль: ") != password:
        raise SystemExit("Пароли не совпадают")
    session_factory = make_session_factory(make_engine(get_settings().database_url))
    with session_factory() as session:
        session.add(User(email=validate_email(args.email), full_name=args.full_name, password_hash=hash_password(password), role=args.role))
        session.commit()
    print(f"Создан {args.role}: {args.email}")


if __name__ == "__main__":
    main()
