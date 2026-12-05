"""Сквозная проверка React-клиента (ЛР 5) в Chromium на МОКАХ Open Library.
Предварительно: tools/build_client_check.sh. Запуск: python3 tools/e2e_lab5.py"""
import asyncio, subprocess, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mock_openlibrary as mock

root = Path(__file__).resolve().parent.parent
out = root / "docs/lab5"; out.mkdir(parents=True, exist_ok=True)
PORT = 8768; URL = f"http://localhost:{PORT}/index.html"; fails = []

def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", str(PORT), "-d", str(root / "client/dist-verify")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1100, "height": 900})
            await ctx.route("https://openlibrary.org/**", mock.api)
            await ctx.route("https://covers.openlibrary.org/**", lambda r: asyncio.ensure_future(r.fulfill(body=mock.PNG, content_type="image/png")))
            pg = await ctx.new_page(); logs = []; failed = []
            pg.on("console", lambda m: logs.append(m.text) if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: logs.append(str(e)))
            pg.on("requestfailed", lambda r: failed.append((r.url, r.failure)))
            R = pg.locator("[data-status]"); seen = mock.seen
            async def wait_status(s): await pg.wait_for_function(f"document.querySelector('[data-status]').dataset.status==='{s}'", timeout=5000)
            async def wait_text(s): await pg.wait_for_function("t => document.querySelector('[data-status]').innerText.includes(t)", arg=s, timeout=5000)
            async def one_block():
                grid = await pg.locator("[data-status] .grid").count(); empty = await pg.locator("[data-status] .empty").count(); spin = await pg.locator("[data-status] .spinner").count()
                return (grid > 0) + (empty > 0) + (spin > 0) == 1

            await pg.goto(URL); await pg.wait_for_selector("#q")
            ok("Начните поиск" in await R.inner_text() and not seen, "до ввода: подсказка, запросов нет")
            await pg.click("#q"); await pg.keyboard.type("dune", delay=60); await wait_status("success")
            ok(len([u for u in seen if "search.json" in u]) == 1, f"debounce: 4 нажатия → 1 запрос ({len(seen)})")
            ok(await pg.locator(".card").count() == 20 and "45" in await pg.inner_text("[aria-live=polite]"), "20 карточек, счётчик 45")
            ok(await pg.locator(".pager button").first.is_disabled() and "1 из 3" in await pg.locator(".pager__info").inner_text(), "пагинация: «Назад» заблокирована")
            await pg.screenshot(path=str(out / "01-normal.png"))
            await pg.click(".pager button >> nth=1"); await wait_status("success")
            ok("page=2" in seen[-1], "стр. 2 запрошена")
            await pg.click(".pager button >> nth=1"); await wait_status("success")
            ok(await pg.locator(".card").count() == 5 and await pg.locator(".pager button").nth(1).is_disabled(), "стр. 3: 5 записей, «Вперёд» заблокирована")
            await pg.select_option("#sort", "new"); await wait_status("success")
            ok("sort=new" in seen[-1] and "page=1" in seen[-1], "смена сортировки → page=1, sort=new")
            await pg.select_option("#genre", "poetry"); await wait_status("success")
            ok("subject%3A%22poetry%22" in seen[-1] or 'subject:"poetry"' in seen[-1].replace("%3A", ":").replace("%22", '"'), "жанр уходит в запрос")
            await pg.check("#only-free"); await wait_status("success"); ok("has_fulltext" in seen[-1].replace("%3A", ":"), "«только с полным текстом» уходит в запрос")
            await pg.click("text=Сбросить фильтры"); await wait_status("success")
            ok(await pg.input_value("#q") == "" , "сброс очищает форму"); 
            # отмена
            await pg.click("#q"); await pg.keyboard.type("slow1"); await pg.wait_for_timeout(500); seen.clear(); failed.clear()
            await pg.keyboard.type("2"); await wait_status("success")
            ok(any("slow1" in f[0] and "slow12" not in f[0] and "ABORTED" in f[1] for f in failed), "устаревший запрос отменён (ERR_ABORTED)")
            ok("Slow12" in await pg.locator(".card__title").first.inner_text(), "показан результат последнего запроса")
            ok(await one_block(), "ровно один блок состояния")
            mock.mode["delay"] = 2.0
            await pg.fill("#q", "dune slowlane"); await wait_status("loading")
            ok(await one_block() and await pg.locator("#q ~ .spinner").count() == 1, "loading: один блок + индикатор у поля")
            await pg.screenshot(path=str(out / "02-slow-4g-loading.png")); await wait_status("success"); mock.mode["delay"] = 0
            await pg.fill("#q", "nothing"); await wait_status("empty")
            ok("Ничего не найдено" in await R.inner_text(), "empty"); await pg.screenshot(path=str(out / "05-empty.png"))
            await pg.fill("#q", "err500"); await wait_text("500"); ok("Повторить" in await R.inner_text(), "5xx + «Повторить»")
            await pg.fill("#q", "err400"); await wait_text("400"); ok("Запрос отклонён" in await R.inner_text(), "4xx — другое сообщение")
            await pg.fill("#q", "dune"); await wait_status("success")
            mock.mode["fail"] = "offline"; await pg.fill("#q", "dune2"); await wait_text("Нет соединения")
            await pg.screenshot(path=str(out / "03-offline.png"))
            mock.mode["fail"] = None; await pg.click("text=Повторить"); await wait_status("success")
            ok(await pg.locator(".card").count() == 20 and await pg.locator(".spinner").count() == 0, "retry после восстановления сети; индикатор снят")
            # список желаемого
            await pg.locator(".card button").nth(0).click(); await pg.locator(".card button").nth(1).click()
            ok(await pg.locator(".nav .badge").inner_text() == "2" and await pg.locator("#wishlist .badge").inner_text() == "2", "Badge в шапке и в списке = 2")
            ok(await pg.locator(".wishlist__item").count() == 2 and await pg.locator(".card button[aria-pressed=true]").count() == 2, "список и кнопки согласованы")
            await pg.select_option("#sort", "rating"); await wait_status("success"); await pg.reload(); await wait_status("success")
            ok(await pg.input_value("#sort") == "rating" and await pg.locator(".wishlist__item").count() == 2, "после перезагрузки: фильтры и список восстановлены")
            await pg.locator(".wishlist__item button").first.click()
            ok(await pg.locator(".wishlist__item").count() == 1 and await pg.locator(".card button[aria-pressed=true]").count() == 1, "удаление из списка")
            await pg.goto(URL + "?api=https://openlibrary.org/wrong"); await pg.fill("#q", "dune"); await wait_text("404")
            ok(True, "неверный URL → 404"); await pg.screenshot(path=str(out / "04-bad-url.png"))
            await pg.goto(URL); await wait_status("success"); await pg.evaluate("localStorage.setItem('booknest:v2','{битый')"); await pg.reload()
            await pg.wait_for_selector("#q"); ok("Начните поиск" in await R.inner_text(), "битый localStorage не ломает приложение")
            for w in (375, 768, 1440):
                await pg.set_viewport_size({"width": w, "height": 900}); await pg.goto(URL); await pg.wait_for_selector("#q")
                ok(await pg.evaluate("document.documentElement.scrollWidth") <= w, f"нет горизонтальной прокрутки на {w}")
            bad = [l for l in logs if "Failed to load resource" not in l]
            ok(not bad, f"консоль без ошибок и предупреждений React: {bad}")
            await b.close()
    finally:
        srv.terminate()
    print("FAILED:", fails) if fails else print("ALL OK"); return 1 if fails else 0
sys.exit(asyncio.run(main()))
