"""Скриншоты страниц ЛР 1. Запуск: python3 tools/shots.py <папка>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parent.parent
out = root / (sys.argv[1] if len(sys.argv) > 1 else "docs/lab1")
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1024, "height": 800})
    for n in ["index", "book", "loan"]:
        pg.goto((root / f"{n}.html").as_uri()); pg.screenshot(path=str(out / f"{n}.png"), full_page=True)
    b.close()
