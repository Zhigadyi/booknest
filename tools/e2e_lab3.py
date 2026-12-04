"""Сквозная проверка ЛР 3 в Chromium. Запуск: python3 tools/e2e_lab3.py"""
import subprocess, sys, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parent.parent
srv = subprocess.Popen(["python3", "-m", "http.server", "8765", "-d", str(root)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1); URL = "http://localhost:8765/index.html"; fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m); (c or fails.append(m))
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx = b.new_context(viewport={"width":1024,"height":900}); pg = ctx.new_page()
        logs = []; pg.on("console", lambda m: logs.append(m.text) if m.type in ("error","warning") else None); pg.on("pageerror", lambda e: logs.append(str(e)))
        pg.goto(URL); cards = lambda: pg.locator(".card").count()
        ok(cards()==40, "40 карточек при старте"); ok("40 из 40" in pg.inner_text("[data-ref=count]"), "счётчик 40 из 40")
        pg.fill("#q", "ТОЛСТОЙ"); ok(cards()==2, "поиск по автору регистронезависимо: 2")
        pg.fill("#q", "мастер"); ok(cards()==1, "поиск по названию: 1")
        pg.fill("#q", ""); pg.select_option("#genre","detective"); ok(cards()==8, "жанр Детектив: 8")
        pg.check("#only-free"); n=cards(); ok(0<n<8, f"только доступные в комбинации с жанром: {n}")
        pg.select_option("#sort","year"); first = pg.locator(".card .card__meta").first.inner_text(); ok("1980" in first, f"сортировка по году, первая: {first}")
        pg.fill("#q","zzzz"); ok(pg.locator(".empty").count()==1 and cards()==0, "пустое состояние с подсказкой")
        pg.click(".empty [data-action=reset]"); ok(cards()==40 and pg.input_value("#q")=="" and pg.input_value("#genre")=="" and not pg.is_checked("#only-free") and pg.input_value("#sort")=="title", "сброс из пустого состояния")
        pg.locator(".card button").nth(0).click(); pg.locator(".card button").nth(5).click()
        ok(pg.inner_text("[data-ref=wish-count]")=="2", "счётчик в шапке = 2"); ok(pg.locator(".card button[aria-pressed=true]").count()==2, "aria-pressed=true у двух")
        ok(pg.locator(".wishlist__item").count()==2, "в списке 2 книги")
        pg.fill("#q","толстой"); pg.select_option("#sort","rating")
        pg.reload(); ok(pg.input_value("#q")=="толстой" and pg.input_value("#sort")=="rating", "фильтры восстановлены после перезагрузки"); ok(pg.inner_text("[data-ref=wish-count]")=="2", "список восстановлен после перезагрузки")
        pg.click("[data-action=reset][data-ref=reset]"); ok(cards()==40, "кнопка сброса в форме")
        pg.locator(".wishlist__item button").first.click(); ok(pg.inner_text("[data-ref=wish-count]")=="1", "удаление из списка")
        pg.evaluate("localStorage.setItem('booknest:v1','{битый json')"); pg.reload(); ok(cards()==40 and pg.inner_text("[data-ref=wish-count]")=="0", "битый localStorage не ломает приложение")
        pg.evaluate("localStorage.setItem('booknest:v1', JSON.stringify({wishlist:[1,2,3], query:'<img src=x onerror=alert(1)>'}))"); pg.reload()
        ok(pg.locator(".empty").count()==1 and pg.locator("img").count()==0, "пользовательский ввод не выполняется как HTML")
        pg.evaluate("localStorage.clear()"); pg.reload()
        for w in (375,768,1440):
            pg.set_viewport_size({"width":w,"height":900}); pg.wait_for_timeout(100)
            ok(pg.evaluate("document.documentElement.scrollWidth")<=w, f"нет горизонтальной прокрутки на {w}")
        ok(not logs, f"консоль без ошибок и предупреждений {logs}")
        # скриншоты
        out = root/"docs/lab3"; out.mkdir(parents=True, exist_ok=True)
        pg.set_viewport_size({"width":1280,"height":900}); pg.screenshot(path=str(out/"01-catalog.png"))
        pg.select_option("#genre","scifi"); pg.check("#only-free"); pg.select_option("#sort","rating"); pg.locator(".card button").nth(0).click(); pg.locator(".card button").nth(1).click()
        pg.screenshot(path=str(out/"02-filters-wishlist.png"))
        pg.fill("#q","zzzz"); pg.screenshot(path=str(out/"03-empty-state.png"))
        pg.fill("#q",""); pg.click("[data-ref=reset]")
        pg.locator("#wishlist").scroll_into_view_if_needed(); pg.screenshot(path=str(out/"04-wishlist.png"))
        pg.set_viewport_size({"width":375,"height":800}); pg.goto(URL); pg.screenshot(path=str(out/"05-mobile.png"))
        b.close()
finally:
    srv.terminate()
print("FAILED:", fails) if fails else print("ALL OK"); sys.exit(1 if fails else 0)
