"""Проверки исходников без запуска FastAPI: требования задания к декораторам, путям и размеру main.py."""

import ast
import re
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"
VERBS = {"get", "create", "add", "update", "delete", "remove", "list", "set", "fetch"}
METHODS = {"get", "post", "patch", "put", "delete"}


def route_decorators():
    for path in (APP / "routers").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.FunctionDef):
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Call) and getattr(dec.func, "attr", None) in METHODS:
                        yield path.name, node.name, dec


def test_every_endpoint_has_status_code_and_response_model_except_204():
    found = list(route_decorators())
    assert len(found) >= 12
    for file, name, dec in found:
        kw = {k.arg: k.value for k in dec.keywords}
        assert "status_code" in kw, f"{file}:{name} без status_code"
        is_204 = isinstance(kw["status_code"], ast.Constant) and kw["status_code"].value == 204
        assert is_204 or "response_model" in kw, f"{file}:{name} без response_model"
        assert "summary" in kw, f"{file}:{name} без summary"


def test_no_verbs_in_paths():
    for _file, _name, dec in route_decorators():
        for segment in re.split(r"[/{}]", ast.literal_eval(dec.args[0]) if dec.args else ""):
            assert segment not in VERBS


def test_main_is_short():
    assert len((APP / "main.py").read_text(encoding="utf-8").splitlines()) <= 60


def test_pagination_dependency_reused_at_least_twice():
    usages = sum(p.read_text(encoding="utf-8").count("PageParams") for p in (APP / "routers").glob("*.py"))
    assert usages >= 2 + 2  # два импорта + два и более использования


def test_no_global_store_and_no_exception_text_in_responses():
    for path in APP.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^(STORE|store|db|DB)\s*=", text, re.M), path
    handlers = (APP / "core" / "handlers.py").read_text(encoding="utf-8")
    assert "str(exc)" not in handlers and "repr(exc)" not in handlers


def test_all_functions_have_annotations():
    for path in APP.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                assert node.returns is not None, f"{path.name}:{node.name} без типа результата"


def _sources(folder: str):
    return [(p, p.read_text(encoding="utf-8")) for p in (APP / folder).rglob("*.py")]


def test_layers_sql_only_in_repositories():
    for folder in ("routers", "services"):
        for path, text in _sources(folder):
            assert not re.search(r"(?<![.\w])(?<!def )(select|insert|update|delete)\(|\.execute\(|\.scalars?\(", text), path
            assert "sqlalchemy" not in text.replace("from sqlalchemy.orm import Session", "").replace(
                "    from sqlalchemy.orm import Session", ""
            ), path


def test_routers_do_not_import_repositories():
    for path, text in _sources("routers"):
        assert "app.repositories" not in text, f"{path.name}: роутер обращается к репозиторию в обход сервиса"


def test_no_create_all_and_no_module_level_session():
    for path, text in _sources("") + [(p, p.read_text(encoding="utf-8")) for p in (APP.parent / "migrations").rglob("*.py")]:
        assert "create_all" not in text, path
        assert not re.search(r"^\w+\s*=\s*(Session|sessionmaker|create_engine)\(", text, re.M), path


def test_sessions_do_not_expire_on_commit():
    assert "expire_on_commit=False" in (APP / "db" / "session.py").read_text(encoding="utf-8")


def test_eager_loading_declared_for_book_lists():
    text = (APP / "repositories" / "books.py").read_text(encoding="utf-8")
    assert "selectinload(Book.author)" in text and "selectinload(Book.genre_links)" in text


def test_connection_string_not_in_code_but_in_env():
    for path, text in _sources(""):
        assert not re.search(r"postgres(ql)?(\+\w+)?://\w+:[^@\s\"']+@", text) or path.name == "export_openapi.py", path
    assert "database_url: str\n" in (APP / "config.py").read_text(encoding="utf-8")


def test_migrations_chain_and_downgrades_exist():
    versions = sorted((APP.parent / "migrations" / "versions").glob("0*.py"))
    assert len(versions) >= 2
    for path in versions:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        assert {"upgrade", "downgrade"} <= names, path.name


def _route_calls(file: str):
    tree = ast.parse((APP / "routers" / file).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and getattr(dec.func, "attr", None) in METHODS:
                    yield node.name, dec.func.attr, {k.arg: k.value for k in dec.keywords}


def test_every_catalog_write_endpoint_requires_librarian():
    writes = 0
    for file in ("books.py", "authors.py"):
        for name, method, kw in _route_calls(file):
            if method in {"post", "patch", "delete"}:
                writes += 1
                assert "dependencies" in kw and "LibrarianOnly" in ast.unparse(kw["dependencies"]), f"{file}:{name} без require_role"
    assert writes == 6


def test_no_schema_declares_password_hash_or_secret_fields():
    for path in (APP / "schemas").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "password_hash" not in text and "is_active" not in text, path.name


def test_every_endpoint_has_response_model_or_204():
    for file in ("auth.py", "users.py", "loans.py", "books.py", "authors.py", "health.py"):
        for name, _method, kw in _route_calls(file):
            is_204 = isinstance(kw.get("status_code"), ast.Constant) and kw["status_code"].value == 204
            assert is_204 or "response_model" in kw, f"{file}:{name}"


def test_no_wildcard_cors_and_no_credentials_with_origin_list():
    text = (APP / "core" / "cors.py").read_text(encoding="utf-8")
    assert '"*"' not in text.replace("allow_methods", "") and "allow_credentials=False" in text


def test_secrets_not_in_repo():
    root = APP.parents[1]
    assert re.search(r"^\.env$", (root / ".gitignore").read_text(encoding="utf-8"), re.M)
    example = (APP.parent / ".env.example").read_text(encoding="utf-8")
    assert re.search(r"^BOOKNEST_SECRET_KEY=$", example, re.M), "в .env.example должен быть пустой SECRET_KEY"
    config = (APP / "config.py").read_text(encoding="utf-8")
    assert re.search(r"secret_key: Annotated\[str, Field\(min_length=32\)\]\n", config), "у secret_key не должно быть значения по умолчанию"


def test_token_lifetimes_are_bounded():
    config = (APP / "config.py").read_text(encoding="utf-8")
    assert "Field(ge=15, le=30)" in config and "Field(ge=1, le=7)" in config


def test_jwt_algorithm_is_pinned_and_payload_is_minimal():
    text = (APP / "core" / "security.py").read_text(encoding="utf-8")
    assert 'ALGORITHM = "HS256"' in text and "algorithms=[ALGORITHM]" in text
    claims = re.search(r"claims = \{(.*?)\}", text, re.S).group(1)
    assert set(re.findall(r'"(\w+)":', claims)) == {"sub", "role", "iat", "exp", "type"}


def test_auth_service_is_built_with_both_limiters():
    text = (APP / "core" / "deps.py").read_text(encoding="utf-8")
    assert "app.state.limiter" in text and "app.state.ip_limiter" in text
