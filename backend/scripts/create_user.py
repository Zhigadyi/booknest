"""Создание пользователя из командной строки (так заводят librarian — через API это сделать нельзя).
Пароль запрашивается интерактивно и в историю командной строки не попадает.
Для автоматизации (развёртывание): --password-env ИМЯ_ПЕРЕМЕННОЙ берёт пароль из окружения (не из аргументов командной строки).
Использование: python scripts/create_user.py EMAIL "Полное имя" [--role librarian|member] [--password-env VAR]"""

import argparse
import getpass
import os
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
    parser.add_argument("--password-env", metavar="VAR", help="взять пароль из переменной окружения")
    args = parser.parse_args()
    if args.password_env:
        password = validate_password(os.environ.get(args.password_env, ""))
    else:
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
