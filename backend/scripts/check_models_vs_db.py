"""Сверка моделей SQLAlchemy со схемой в БД БЕЗ запуска SQLAlchemy (разбор app/db/models.py через ast).

Сравнивает: таблицы, столбцы (и их NOT NULL), имена ограничений/индексов, ON DELETE внешних ключей.
Использование: python scripts/check_models_vs_db.py [база]  (PG* заданы; в базе применены миграции 0001–0002)."""

import ast
import subprocess
import sys
from pathlib import Path

MODELS = Path(__file__).resolve().parents[1] / "app" / "db" / "models.py"
DB = sys.argv[1] if len(sys.argv) > 1 else "booknest"


def psql(sql: str) -> list[list[str]]:
    out = subprocess.run(["psql", "-At", "-F", "|", "-d", DB, "-c", sql], capture_output=True, text=True, check=True).stdout
    return [line.split("|") for line in out.splitlines() if line]


def kw(call: ast.Call, name: str) -> ast.expr | None:
    return next((k.value for k in call.keywords if k.arg == name), None)


def const(node: ast.expr | None) -> str | None:
    return node.value if isinstance(node, ast.Constant) else None


def model_side() -> tuple[dict[str, dict[str, bool]], set[str], dict[str, str]]:
    tables: dict[str, dict[str, bool]] = {}
    names: set[str] = set()
    ondelete: dict[str, str] = {}
    for cls in ast.parse(MODELS.read_text(encoding="utf-8")).body:
        if not isinstance(cls, ast.ClassDef):
            continue
        table = next(
            (
                const(s.value)
                for s in cls.body
                if isinstance(s, ast.Assign) and getattr(s.targets[0], "id", "") == "__tablename__"
            ),
            None,
        )
        if not table:
            continue
        columns: dict[str, bool] = {}
        for stmt in cls.body:
            if (
                isinstance(stmt, ast.AnnAssign)
                and isinstance(stmt.value, ast.Call)
                and getattr(stmt.value.func, "id", "") == "mapped_column"
            ):
                annotation = ast.unparse(stmt.annotation)
                is_pk = const(kw(stmt.value, "primary_key")) is True or (
                    kw(stmt.value, "primary_key") is not None and ast.unparse(kw(stmt.value, "primary_key")) == "True"
                )
                columns[stmt.target.id] = (not is_pk) and "None" in annotation  # type: ignore[union-attr]  # True = допускает NULL
        tables[table] = columns
        for node in ast.walk(cls):
            if isinstance(node, ast.Call):
                fn = getattr(node.func, "id", "")
                if fn in {"CheckConstraint", "UniqueConstraint", "ForeignKey"} and const(kw(node, "name")):
                    names.add(const(kw(node, "name")))  # type: ignore[arg-type]
                if fn == "ForeignKey" and const(kw(node, "name")):
                    ondelete[const(kw(node, "name"))] = const(kw(node, "ondelete"))  # type: ignore[index,assignment]
                if fn == "Index":
                    names.add(const(node.args[0]))  # type: ignore[arg-type]
    for node in ast.walk(ast.parse(MODELS.read_text(encoding="utf-8"))):  # Index(...) после классов
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Index":
            names.add(const(node.args[0]))  # type: ignore[arg-type]
    return tables, names, ondelete


tables, names, ondelete = model_side()
db_tables: dict[str, dict[str, bool]] = {}
for table, column, nullable in psql(
    "select table_name, column_name, is_nullable from information_schema.columns where table_schema='public'"
):
    db_tables.setdefault(table, {})[column] = nullable == "YES"
db_names = {
    r[0] for r in psql("select conname from pg_constraint where connamespace='public'::regnamespace and contype in ('c','u','f')")
}
db_names |= {r[0] for r in psql("select indexname from pg_indexes where schemaname='public' and indexname not like '%\\_pkey'")}
db_ondelete = {
    r[0]: {"a": "NO ACTION", "r": "RESTRICT", "c": "CASCADE", "n": "SET NULL"}[r[1]]
    for r in psql("select conname, confdeltype from pg_constraint where contype='f'")
}
problems = []
if set(tables) != set(db_tables):
    problems.append(f"таблицы: модели {sorted(tables)} ≠ БД {sorted(db_tables)}")
for table in set(tables) & set(db_tables):
    if tables[table] != db_tables[table]:
        problems.append(f"{table}: модели {tables[table]} ≠ БД {db_tables[table]}")
if names != db_names:
    problems.append(
        f"имена ограничений/индексов: только в моделях {sorted(names - db_names)}; только в БД {sorted(db_names - names)}"
    )
if ondelete != db_ondelete:
    problems.append(f"ON DELETE: модели {ondelete} ≠ БД {db_ondelete}")
print(
    "\n".join(problems)
    or f"OK: {len(tables)} таблиц, {sum(map(len, tables.values()))} столбцов, {len(names)} ограничений/индексов, {len(ondelete)} FK совпадают"
)
sys.exit(1 if problems else 0)
