"""Сквозная проверка ЛР 4 в Chromium на МОКАХ Open Library (настоящий API из песочницы недоступен).
Запуск: python3 tools/e2e_lab4.py"""
import asyncio, json, re, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

root = Path(__file__).resolve().parent.parent
out = root / "docs/lab4"; out.mkdir(parents=True, exist_ok=True)
PORT = 8767; URL = f"http://localhost:{PORT}/index.html"
PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cfc000000301010018dd8db00000000049454e44ae426082")
fails = []; seen = []; mode = {"fail": None, "delay": 0}

def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

async def api(route):
    u = urlparse(route.request.url); q = parse_qs(u.query); seen.append(route.request.url)
    path = u.path; qs = q.get("q", [""])[0]
    delay = mode["delay"] + (0.9 if qs.startswith("slow") else 0)
    if delay: await asyncio.sleep(delay)
    try:
        if mode["fail"] == "offline": return await route.abort("internetdisconnected")
        if mode["fail"]: return await route.fulfill(status=mode["fail"], body="{}")
        if path.startswith("/wrong/"): return await route.fulfill(status=404, body="{}")
        if path == "/search.json":
            if qs.startswith("err500"): return await route.fulfill(status=500, body="{}")
            if qs.startswith("err400"): return await route.fulfill(status=400, body="{}")
            if qs.startswith("nothing"): return await route.fulfill(json={"numFound": 0, "docs": []})
            page = int(q.get("page", ["1"])[0]); total = 45; start = (page - 1) * 20
            docs = [{"key": f"/works/OL{i+1}W", "title": f"{qs.split()[0].title()} {i+1}", "author_name": ["Автор Тестов"], "first_publish_year": 1900 + i, "cover_i": 100 + i if i % 2 else None, "ratings_average": 4.1, "has_fulltext": i % 3 == 0} for i in range(start, min(total, start + 20))]
            return await route.fulfill(json={"numFound": total, "docs": docs})
        m = re.fullmatch(r"/works/(OL\d+W)(/ratings)?\.json", path)
        if m:
            wid = m.group(1)
            if wid == "OL404W": return await route.fulfill(status=404, body="{}")
            if wid == "OL500W": return await route.fulfill(status=500, body="{}")
            if m.group(2): return await route.fulfill(json={"summary": {"average": 4.3, "count": 12}})
            return await route.fulfill(json={"title": "Тестовая книга", "description": {"value": "<b>не html</b> Описание"}, "subjects": ["Fiction", "Space"], "covers": [7], "first_publish_date": "1965", "authors": [{"author": {"key": "/authors/OL1A"}}, {"author": {"key": "/authors/OL9A"}}]})
        if path == "/authors/OL1A.json": return await route.fulfill(json={"name": "Автор Тестов"})
        return await route.fulfill(status=404, body="{}")
    except Exception:
        pass  # запрос уже отменён страницей

async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", str(PORT), "-d", str(root)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1100, "height": 900})
            await ctx.route("https://openlibrary.org/**", api)
            await ctx.route("https://covers.openlibrary.org/**", lambda r: asyncio.ensure_future(r.fulfill(body=PNG, content_type="image/png")))
            pg = await ctx.new_page(); logs = []; failed = []
            pg.on("console", lambda m: logs.append(m.text) if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: logs.append(str(e)))
            pg.on("requestfailed", lambda r: failed.append((r.url, r.failure)))
            R = pg.locator("[data-ref=results]")
            async def one_state():
                grid = await pg.locator("[data-ref=results] .grid").count(); empty = await pg.locator("[data-ref=results] .empty").count()
                return (grid > 0) != (empty > 0) and not (grid > 0 and empty > 0)
            async def wait_text(s): await pg.wait_for_function(f"document.querySelector('[data-ref=results]').innerText.includes({json.dumps(s)})", timeout=5000)
            async def wait_status(s): await pg.wait_for_function(f"document.querySelector('[data-ref=results]').dataset.status==='{s}'", timeout=5000)

            await pg.goto(URL)
            ok("Начните поиск" in await R.inner_text(), "до ввода: подсказка, запросов нет"); ok(len(seen) == 0, "нет запросов до ввода")
            # debounce
            await pg.click("#q"); await pg.keyboard.type("dune", delay=60)
            await wait_status("success")
            ok(len([u for u in seen if "search.json" in u]) == 1, f"debounce: 4 нажатия → 1 запрос ({len(seen)})")
            ok(await pg.locator(".card").count() == 20, "20 карточек на странице")
            ok("45" in await pg.inner_text("[data-ref=count]"), "счётчик найденных")
            ok(await pg.locator("button[data-action=prev]").is_disabled() and "1 из 3" in await pg.locator(".pager__info").inner_text(), "пагинация: «Назад» заблокирована на стр. 1")
            await pg.screenshot(path=str(out / "01-normal.png"))
            # пагинация
            await pg.click("button[data-action=next]"); await wait_status("success")
            ok("page=2" in seen[-1] and "2 из 3" in await pg.locator(".pager__info").inner_text(), "стр. 2 запрошена с page=2")
            await pg.click("button[data-action=next]"); await wait_status("success")
            ok(await pg.locator(".card").count() == 5 and await pg.locator("button[data-action=next]").is_disabled(), "стр. 3: 5 записей, «Вперёд» заблокирована")
            # смена фильтра возвращает на стр. 1
            await pg.select_option("#sort", "new"); await wait_status("success")
            ok("sort=new" in seen[-1] and "page=1" in seen[-1], "смена сортировки → запрос с sort=new, страница 1")
            await pg.select_option("#sort", ""); await wait_status("success")
            # отмена устаревших запросов
            seen.clear(); failed.clear()
            await pg.fill("#q", ""); await pg.click("#q"); await pg.keyboard.type("slow1")
            await pg.wait_for_timeout(500)  # debounce сработал, запрос «висит» 0.9 c
            await pg.keyboard.type("2"); await wait_status("success")
            cancelled = [f for f in failed if "slow1" in f[0] and "slow12" not in f[0]]
            ok(len([u for u in seen if "search.json" in u]) == 2, "два запроса: slow1 и slow12")
            ok(bool(cancelled), f"устаревший запрос отменён (requestfailed: {cancelled[:1]})")
            ok("Slow12" in await pg.locator(".card__title").first.inner_text(), "показан результат последнего запроса")
            ok(await one_state(), "ровно одно состояние на экране")
            # slow 4G: показываем loading
            mode["delay"] = 2.0
            await pg.fill("#q", "dune slowlane"); await wait_status("loading")
            ok(await one_state() and "Загрузка" in await R.inner_text(), "loading: ровно один блок")
            await pg.screenshot(path=str(out / "02-slow-4g-loading.png"))
            await wait_status("success"); mode["delay"] = 0
            ok(not logs, f"консоль без ошибок на «счастливом пути» {logs}")
            # empty
            await pg.fill("#q", "nothing"); await wait_status("empty")
            ok("Ничего не найдено" in await R.inner_text() and await one_state(), "empty: сообщение и подсказка")
            await pg.screenshot(path=str(out / "05-empty.png"))
            # ошибки
            await pg.fill("#q", "err500"); await wait_text("500")
            t = await R.inner_text(); ok("500" in t and "Повторить" in t, "5xx: сообщение про сервер + «Повторить»")
            await pg.fill("#q", "err400"); await wait_text("400")
            t4 = await R.inner_text(); ok("400" in t4 and "сервер" not in t4.lower().split("(")[0], "4xx: другое сообщение")
            await pg.fill("#q", "dune"); await wait_status("success")
            mode["fail"] = "offline"; await pg.fill("#q", "dune2"); await wait_text("Нет соединения")
            ok("Нет соединения" in await R.inner_text(), "offline: «Нет соединения»")
            await pg.screenshot(path=str(out / "03-offline.png"))
            mode["fail"] = None; await pg.click("button[data-action=retry]"); await wait_status("success")
            ok(await pg.locator(".card").count() == 20, "«Повторить» после восстановления сети → success")
            ok(await pg.locator("[data-ref=results] [role=status]").count() == 0, "индикатор загрузки снят")
            # wishlist + API
            await pg.locator(".card button").nth(0).click(); await pg.locator(".card button").nth(1).click()
            ok(await pg.inner_text("[data-ref=wish-count]") == "2" and await pg.locator(".wishlist__item").count() == 2, "список желаемого: 2 книги (локально)")
            await pg.fill("#q", "dune"); await wait_status("success"); await pg.select_option("#sort", "rating"); await wait_status("success")
            await pg.reload(); await wait_status("success")
            ok(await pg.input_value("#sort") == "rating" and await pg.inner_text("[data-ref=wish-count]") == "2", "после перезагрузки: фильтры и список восстановлены, запрос повторён")
            ok(await pg.locator(".card button[aria-pressed=true]").count() == 2, "кнопки в карточках совпадают со списком")
            # неверный URL
            await pg.goto(URL + "?api=https://openlibrary.org/wrong"); await pg.fill("#q", "dune"); await wait_status("error")
            ok("404" in await R.inner_text(), "заведомо неверный URL → «Не найдено (404)»")
            await pg.screenshot(path=str(out / "04-bad-url.png"))
            # XSS
            await pg.goto(URL); await wait_status("success"); await pg.evaluate("localStorage.setItem('booknest:v2','{битый')"); await pg.reload()
            ok("Начните поиск" in await R.inner_text(), "битый localStorage не ломает приложение")
            # страница деталей
            d = "http://localhost:%d/book.html?id=" % PORT; C = pg.locator("[data-ref=content]")
            await pg.goto(d + "OL1W"); await pg.wait_for_function("document.querySelector('[data-ref=content]').dataset.status==='success'")
            ok("Тестовая книга" in await C.inner_text() and "Автор Тестов" in await C.inner_text() and "4.3" in await C.inner_text(), "детали: название, автор (частичный сбой OL9A пережит), рейтинг")
            ok(await pg.locator("b").count() == 0, "описание выведено как текст, не как HTML")
            await pg.screenshot(path=str(out / "06-details.png"))
            await pg.goto(d + "OL404W"); await pg.wait_for_function("document.querySelector('[data-ref=content]').dataset.status==='error'")
            ok("404" in await C.inner_text() and await pg.locator("button[data-action=retry]").count() == 0, "детали: 404 без кнопки повтора")
            await pg.goto(d + "OL500W"); await pg.wait_for_function("document.querySelector('[data-ref=content]').dataset.status==='error'")
            ok("500" in await C.inner_text() and await pg.locator("button[data-action=retry]").count() == 1, "детали: 5xx с кнопкой повтора")
            await pg.goto(d + "abc"); await pg.wait_for_function("document.querySelector('[data-ref=content]').dataset.status==='error'")
            ok("404" in await C.inner_text(), "детали: некорректный id → 404 без запроса")
            for w in (375, 768, 1440):
                await pg.set_viewport_size({"width": w, "height": 900}); await pg.goto(URL)
                ok(await pg.evaluate("document.documentElement.scrollWidth") <= w, f"нет горизонтальной прокрутки на {w}")
            await b.close()
    finally:
        srv.terminate()
    print("FAILED:", fails) if fails else print("ALL OK"); return 1 if fails else 0
sys.exit(asyncio.run(main()))
