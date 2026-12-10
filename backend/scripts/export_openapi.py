"""Экспорт схемы OpenAPI: python scripts/export_openapi.py [путь]. По умолчанию — backend/openapi.json."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "openapi.json"
    schema = create_app(Settings(database_url="postgresql+psycopg://openapi:none@localhost/none")).openapi()
    target.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OpenAPI записан в {target}")


if __name__ == "__main__":
    main()
