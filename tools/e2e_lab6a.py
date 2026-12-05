"""ЛР 6, часть A: Context темы и пользователя, useFetch/useBooks. Нужна сборка tools/build_client_check.sh.
Запуск: python3 tools/e2e_lab6a.py (сценарии каталога — в tools/e2e_lab5.py, они должны проходить тоже)"""
import asyncio, re, subprocess, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mock_openlibrary as mock

root = Path(__file__).resolve().parent.parent; PORT = 8769; URL = f"http://localhost:{PORT}/index.html"; fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", str(PORT), "-d", str(root / "client/dist-verify")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for scheme in ("light", "dark"):
                ctx = await b.new_context(color_scheme=scheme); await ctx.route("https://openlibrary.org/**", mock.api)
                pg = await ctx.new_page(); logs = []; pg.on("console", lambda m: logs.append(m.text) if m.type in ("error", "warning") else None)
                await pg.goto(URL); await pg.wait_for_selector("#q")
                theme = lambda: pg.evaluate("document.documentElement.dataset.theme")
                bg = lambda: pg.evaluate("getComputedStyle(document.body).backgroundColor")
                ok(await theme() == scheme, f"системная тема {scheme} → data-theme={scheme}")
                before = await bg(); await pg.click("text=/Светлая|Тёмная/"); other = "dark" if scheme == "light" else "light"
                ok(await theme() == other and await bg() != before, f"переключатель: {scheme} → {other}, фон изменился")
                await pg.reload(); await pg.wait_for_selector("#q"); ok(await theme() == other, "выбор темы сохранён после перезагрузки")
                if scheme == "light":
                    ok(await pg.locator("text=Войти").count() == 1 and await pg.locator(".account__name").count() == 0, "по умолчанию не вошли")
                    await pg.click("text=Войти"); ok(await pg.inner_text(".account__name") == "Читатель", "вход (заглушка): имя в шапке")
                    await pg.reload(); await pg.wait_for_selector("#q"); ok(await pg.locator(".account__name").count() == 1, "пользователь восстановлен")
                    await pg.click("text=Выйти"); ok(await pg.locator(".account__name").count() == 0, "выход")
                    # отмена при размонтировании/смене параметров: устаревший ответ не перетирает новый
                    await pg.click("#q"); await pg.keyboard.type("slowaa"); await pg.wait_for_timeout(500); await pg.keyboard.type("b")
                    await pg.wait_for_function("document.querySelector('[data-status]').dataset.status==='success'")
                    ok("Slowaab" in await pg.locator(".card__title").first.inner_text(), "useFetch: показан ответ на последний запрос")
                ok(not logs, f"консоль чистая {logs}"); await ctx.close()
            await b.close()
    finally: srv.terminate()
    print("FAILED:", fails) if fails else print("ALL OK"); return 1 if fails else 0
sys.exit(asyncio.run(main()))
