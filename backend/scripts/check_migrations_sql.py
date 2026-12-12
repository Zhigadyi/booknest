"""Проверка SQL миграций на настоящем PostgreSQL БЕЗ Alembic (его может не быть под рукой).

Подставляет вместо alembic.op заглушку, которая копит SQL из op.execute, и прогоняет цепочку через psql:
upgrade 0001 → 0002, сравнение со схемой части A, downgrade 0002 → 0001 → пустая база.
Использование (PG* переменные окружения заданы): python scripts/check_migrations_sql.py [имя_базы]
Это проверка SQL, а не замена `alembic upgrade head`: графа ревизий и env.py она не касается."""

import importlib.util
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = sys.argv[1] if len(sys.argv) > 1 else "booknest_migcheck"
captured: list[str] = []
sys.modules["alembic"] = types.SimpleNamespace(op=types.SimpleNamespace(execute=captured.append))  # type: ignore[assignment]


def load(name: str) -> types.ModuleType:
    path = next((ROOT / "migrations" / "versions").glob(f"{name}_*.py"))
    spec = importlib.util.spec_from_file_location(f"mig_{name}", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def psql(sql: str, db: str = DB) -> str:
    result = subprocess.run(
        ["psql", "-q", "-At", "-v", "ON_ERROR_STOP=1", "-d", db, "-c", sql], capture_output=True, text=True, check=False
    )
    if result.returncode:
        raise SystemExit(f"SQL упал: {result.stderr}")
    return result.stdout


def run(step: str, module: types.ModuleType) -> None:
    captured.clear()
    getattr(module, step)()
    for statement in captured:
        psql(statement)


def dump() -> str:
    out = subprocess.run(["pg_dump", "-s", "--no-owner", "-d", DB], capture_output=True, text=True, check=True).stdout
    return "\n".join(
        line for line in out.splitlines() if line and not line.startswith(("--", "SET ", "SELECT pg_catalog", "\\restrict", "\\unrestrict"))
    )


def tables() -> str:
    return psql("select string_agg(tablename, ',' order by tablename) from pg_tables where schemaname='public'").strip()


subprocess.run(["dropdb", "--if-exists", DB], check=True)
subprocess.run(["createdb", DB], check=True)
m1, m2, m3 = load("0001"), load("0002"), load("0003")
assert m3.down_revision == m2.revision and m2.down_revision == m1.revision and m1.down_revision is None, "цепочка ревизий нарушена"
run("upgrade", m1)
run("upgrade", m2)
run("upgrade", m3)
print("после upgrade head:", tables())
expected = tables()
mine = dump()
subprocess.run(["dropdb", DB], check=True)
subprocess.run(["createdb", DB], check=True)
for f in ("schema.sql", "indexes.sql", "auth.sql"):
    psql((ROOT.parent / "db" / f).read_text(encoding="utf-8").replace("BEGIN;", "").replace("COMMIT;", ""))
reference = dump()
print("схема миграций == db/schema.sql + db/indexes.sql:", mine == reference)
if mine != reference:
    Path("/tmp/mig.sql").write_text(mine)
    Path("/tmp/ref.sql").write_text(reference)
    raise SystemExit("схемы различаются: сравните /tmp/mig.sql и /tmp/ref.sql")
subprocess.run(["dropdb", DB], check=True)
subprocess.run(["createdb", DB], check=True)
run("upgrade", m1)
run("upgrade", m2)
psql("INSERT INTO users (email, full_name) VALUES ('old@example.com', 'Старый читатель')")  # данные до миграции 0003
run("upgrade", m3)
print(
    "существующий читатель получил непригодный хеш '!', роль member:",
    psql("select password_hash || role || is_active from users").strip() == "!membertrue",
)
run("downgrade", m3)
print(
    "после downgrade 0003 столбца password_hash нет:",
    psql("select count(*) from information_schema.columns where table_name='users' and column_name='password_hash'").strip() == "0",
)
run("downgrade", m2)
print(
    "после downgrade -1 таблицы целы:",
    tables() == expected,
    "| индексов loans_*_idx:",
    psql("select count(*) from pg_indexes where indexname in ('loans_active_due_idx','loans_book_id_idx')").strip(),
)
run("downgrade", m1)
print("после downgrade base таблиц:", repr(tables()))
run("upgrade", m1)
run("upgrade", m2)
run("upgrade", m3)
print("повторный upgrade head:", tables() == expected)
subprocess.run(["dropdb", DB], check=True)
