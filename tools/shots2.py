"""Скриншоты ЛР 2 (3 ширины x 2 темы) и проверка горизонтальной прокрутки."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parent.parent; out = root/"docs/lab2"; out.mkdir(parents=True, exist_ok=True)
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ["light","dark"]:
        for w,h in [(375,800),(768,900),(1440,900),(320,700)]:
            ctx = b.new_context(viewport={"width":w,"height":h}, color_scheme=scheme); pg = ctx.new_page()
            for n in ["index","book","loan"]:
                pg.goto((root/f"{n}.html").as_uri())
                sw = pg.evaluate("document.documentElement.scrollWidth")
                if sw > w: bad += 1; print("OVERFLOW", n, w, scheme, sw)
                if w != 320 and ((scheme=="light") or n=="index"):
                    pg.screenshot(path=str(out/f"{n}-{w}-{scheme}.png"), full_page=True)
            ctx.close()
    b.close()
print("overflow:", bad)
