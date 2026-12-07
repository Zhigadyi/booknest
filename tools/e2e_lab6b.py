"""ЛР 6, часть B: маршруты, URL-состояние, защищённый раздел, формы, ошибки 422/409/5xx.
ВАЖНО: в среде без npm приложение собирается с ДВОЙНИКАМИ react-router-dom / react-hook-form (tools/shims),
поэтому проверяется логика НАШЕГО кода, а не сами библиотеки. Открытие настоящей сборки (npm run build) — отдельно.
Open Library — моки (tools/mock_openlibrary.py); собственный API — настоящий server-stub/server.mjs.
Запуск: tools/build_client_check.sh && python3 tools/e2e_lab6b.py"""
import asyncio, os, subprocess, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mock_openlibrary as mock

root = Path(__file__).resolve().parent.parent; dist = root / "client/dist-verify"
out = root / "docs/lab6b"; out.mkdir(parents=True, exist_ok=True)
WEB, API = 8770, 8771; B = f"http://localhost:{WEB}"; fails = []; posts = []; state = {"delay": 0}
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

async def own_api(route):
    req = route.request
    if req.method in ("POST", "PUT"): posts.append((req.method, req.url))
    if state["delay"]: await asyncio.sleep(state["delay"])
    await route.fulfill(response=await route.fetch(url=req.url.replace(f"localhost:{WEB}", f"localhost:{API}")))

async def spa(route):
    from urllib.parse import urlparse
    path = urlparse(route.request.url).path
    if route.request.resource_type == "document" and "." not in path.rsplit("/", 1)[-1]: await route.fulfill(path=str(dist / "index.html"), content_type="text/html")
    else: await route.continue_()

async def new_page(b, **kw):
    ctx = await b.new_context(viewport={"width": 1100, "height": 900}, **kw)
    await ctx.route("https://openlibrary.org/**", mock.api)
    await ctx.route("https://covers.openlibrary.org/**", lambda r: asyncio.ensure_future(r.fulfill(body=mock.PNG, content_type="image/png")))
    await ctx.route(f"{B}/**", spa); await ctx.route(f"{B}/api/v1/**", own_api)  # позже зарегистрированный маршрут приоритетнее
    pg = await ctx.new_page(); logs = []
    pg.on("console", lambda m: logs.append(m.text) if m.type in ("error", "warning") and "Failed to load resource" not in m.text else None)
    pg.on("pageerror", lambda e: logs.append(str(e))); pg.logs = logs
    return ctx, pg

async def main():
    web = subprocess.Popen(["python3", "-m", "http.server", str(WEB), "-d", str(dist)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    api = subprocess.Popen(["node", str(root / "server-stub/server.mjs")], env={**os.environ, "PORT": str(API)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1.2)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx, pg = await new_page(b)
            ok_status = lambda s: pg.wait_for_function(f"document.querySelector('[data-status]')?.dataset.status==='{s}'", timeout=5000)
            # ---- маршруты и layout ----
            await pg.goto(B + "/"); await pg.wait_for_selector("h1")
            ok(pg.url == B + "/books", "/ перенаправляет на /books")
            ok(await pg.locator("nav a[aria-current=page]").inner_text() == "Каталог", "активный пункт меню — «Каталог» (aria-current)")
            ok(await pg.locator("header").count() == 1 and await pg.locator("footer").count() == 1, "общий layout: шапка и подвал")
            await pg.goto(B + "/nope/deep"); await pg.wait_for_selector("text=404")
            ok("Страница не найдена" in await pg.inner_text("main") and await pg.locator("header").count() == 1, "маршрут * → 404 внутри layout")
            await pg.screenshot(path=str(out / "06-not-found.png"))
            # ---- состояние в URL ----
            await pg.goto(B + "/books"); await pg.click("#q"); await pg.keyboard.type("dune", delay=60); await ok_status("success")
            await pg.select_option("#genre", "poetry"); await ok_status("success")
            await pg.click(".pager button >> nth=1"); await ok_status("success")
            await pg.wait_for_function("location.search.includes('page=2')")
            url = pg.url; ok(all(k in url for k in ("q=dune", "genre=poetry", "page=2")), f"фильтры и страница в URL: {url.replace(B, '')}")
            await pg.screenshot(path=str(out / "01-catalog-url.png"))
            ctx2, pg2 = await new_page(b)  # «приватное окно»: пустой localStorage
            mock.seen.clear(); await pg2.goto(url); await pg2.wait_for_selector(".card")
            ok(await pg2.input_value("#q") == "dune" and await pg2.input_value("#genre") == "poetry", "ссылка в новом окне воспроизводит поля фильтров")
            ok("page=2" in mock.seen[-1], "и номер страницы (запрос с page=2)"); await ctx2.close()
            await pg.go_back(); await pg.wait_for_function("!location.search.includes('page=2')")
            ok("page=2" not in pg.url and "genre=poetry" in pg.url, "кнопка «Назад» браузера возвращает предыдущее состояние")
            await pg.goto(B + "/books?genre=hack&page=-5&sort=zzz"); await pg.wait_for_selector("#q")
            ok(await pg.input_value("#genre") == "" and await pg.input_value("#sort") == "", "мусор в URL не ломает страницу")
            # ---- состояния каталога (перенесены из сценариев ЛР 5) ----
            await pg.goto(B + "/books"); await pg.wait_for_selector("#q"); mock.seen.clear()
            ok("Начните поиск" in await pg.inner_text("[data-status]"), "каталог без запроса: подсказка, запросов нет")
            await pg.click("#q"); await pg.keyboard.type("dune", delay=60); await ok_status("success")
            ok(len([u for u in mock.seen if "search.json" in u]) == 1, "debounce: 4 нажатия → 1 запрос")
            ok(await pg.locator(".card").count() == 20 and "45" in await pg.inner_text("[aria-live=polite]"), "20 карточек, счётчик 45")
            mock.seen.clear(); failed = []; pg.on("requestfailed", lambda r: failed.append((r.url, r.failure)))
            await pg.fill("#q", ""); await pg.click("#q"); await pg.keyboard.type("slow1"); await pg.wait_for_timeout(500); await pg.keyboard.type("2"); await ok_status("success")
            ok(any("slow1" in f[0] and "slow12" not in f[0] and "ABORTED" in f[1] for f in failed), "устаревший запрос отменён (ERR_ABORTED)")
            ok("Slow12" in await pg.locator(".card__title").first.inner_text(), "показан ответ на последний запрос")
            mock.mode["delay"] = 2.0; await pg.fill("#q", "dune slowlane"); await ok_status("loading")
            ok(await pg.locator("[data-status] .spinner").count() == 1 and await pg.locator("[data-status] .grid").count() == 0, "loading: один блок состояния")
            await pg.screenshot(path=str(out / "07-loading.png")); await ok_status("success"); mock.mode["delay"] = 0
            await pg.fill("#q", "nothing"); await ok_status("empty"); ok("Ничего не найдено" in await pg.inner_text("[data-status]"), "empty")
            await pg.fill("#q", "err500"); await pg.wait_for_function("document.querySelector('[data-status]').innerText.includes('500')"); ok("Повторить" in await pg.inner_text("[data-status]"), "5xx + «Повторить»")
            await pg.fill("#q", "dune"); await ok_status("success"); mock.mode["fail"] = "offline"; await pg.fill("#q", "dune2")
            await pg.wait_for_function("document.querySelector('[data-status]').innerText.includes('Нет соединения')"); mock.mode["fail"] = None
            await pg.click("text=Повторить"); await ok_status("success"); ok(await pg.locator(".card").count() == 20, "offline → «Повторить» → успех")
            # ---- тема ----
            before = await pg.evaluate("getComputedStyle(document.body).backgroundColor"); await pg.click("text=/Светлая|Тёмная/")
            ok(await pg.evaluate("getComputedStyle(document.body).backgroundColor") != before and await pg.evaluate("document.documentElement.dataset.theme") in ("light", "dark"), "переключатель темы меняет оформление")
            await pg.click("text=/Светлая|Тёмная/")
            # ---- детали ----
            await pg.goto(B + "/books/OL1W"); await pg.wait_for_selector("article.book")
            ok("Тестовая книга" in await pg.inner_text("h1") and "Автор Тестов" in await pg.inner_text("main"), "детали по прямому адресу (обновление страницы работает)")
            await pg.screenshot(path=str(out / "02-details.png"))
            await pg.goto(B + "/books/OL404W"); await pg.wait_for_selector("[role=alert]")
            ok("404" in await pg.inner_text("[role=alert]") and await pg.locator("[role=alert] button").count() == 0, "404 от API: сообщение без кнопки повтора")
            await pg.goto(B + "/books/OL500W"); await pg.wait_for_selector("[role=alert]")
            ok("500" in await pg.inner_text("[role=alert]") and await pg.locator("[role=alert] button").count() == 1, "5xx: сообщение с кнопкой повтора")
            await pg.goto(B + "/books/abc"); await pg.wait_for_selector("[role=alert]"); ok("404" in await pg.inner_text("[role=alert]"), "некорректный id → 404")
            # ---- защищённый раздел ----
            await pg.goto(B + "/wishlist"); await pg.wait_for_selector("#login-name")
            ok(pg.url.endswith("/login"), "без входа /wishlist → /login"); await pg.screenshot(path=str(out / "05-login-redirect.png"))
            await pg.click("button[type=submit]"); ok("минимум 2" in await pg.inner_text("#login-name-error"), "форма входа валидируется")
            await pg.fill("#login-name", "Аня"); await pg.click("button[type=submit]"); await pg.wait_for_selector("h1:has-text('Мой список')")
            ok(pg.url.endswith("/wishlist"), "после входа — возврат на исходный /wishlist")
            await pg.reload(); await pg.wait_for_selector("h1:has-text('Мой список')"); ok(True, "вход переживает перезагрузку")
            # ---- список желаемого ----
            await pg.goto(B + "/books?q=dune"); await ok_status("success"); await pg.locator(".card button").nth(0).click(); await pg.locator(".card button").nth(2).click()
            ok(await pg.locator("header .badge").inner_text() == "2", "счётчик в шапке = 2")
            await pg.click("header >> text=Мой список"); await pg.wait_for_selector(".wishlist__item")
            ok(await pg.locator(".wishlist__item").count() == 2, "страница списка показывает 2 книги"); await pg.locator(".wishlist__item button").first.click()
            ok(await pg.locator(".wishlist__item").count() == 1, "удаление из списка")
            # ---- форма: клиентская валидация ----
            await pg.goto(B + "/books/new"); await pg.wait_for_selector("#title"); posts.clear()
            await pg.click("button[type=submit]")
            alerts = pg.locator("form .form__error"); n = await alerts.count()
            ok(n == 8, f"пустая форма: ошибки на всех 8 обязательных полях, описание необязательно ({n})"); ok(not posts, "невалидная форма на сервер не уходит")
            ok(await pg.locator("#title").get_attribute("aria-invalid") == "true" and (await pg.locator("#title").get_attribute("aria-describedby")) == "title-error", "aria-invalid и aria-describedby на поле")
            ok(await pg.evaluate("document.activeElement.id") == "title", "фокус на первом невалидном поле")
            ok(await pg.locator("#title-error").get_attribute("role") == "alert", "сообщение об ошибке — role=alert")
            await pg.fill("#title", "Тест"); await pg.fill("#author", "Автор Новый"); await pg.fill("#isbn", "978-3-16-148410-0"); await pg.fill("#year", "2001")
            await pg.select_option("#genre", "science"); await pg.fill("#pages", "100"); await pg.fill("#copiesTotal", "2"); await pg.fill("#copiesAvailable", "5")
            await pg.click("button[type=submit]"); ok("больше, чем всего" in await pg.inner_text("#copiesAvailable-error"), "межполевое правило: доступных ≤ всего")
            ok(not posts, "и с ним на сервер не уходит"); await pg.screenshot(path=str(out / "03-form-client-errors.png"))
            # ---- серверные ошибки ----
            await pg.fill("#copiesAvailable", "1"); await pg.fill("#isbn", "9780306406158"); await pg.fill("#year", "2001")
            await pg.click("button[type=submit]"); await pg.wait_for_selector("#isbn-error")
            ok("контрольная цифра" in await pg.inner_text("#isbn-error") and await pg.locator("#title-error").count() == 0, "422: ошибка сервера на конкретном поле (ISBN), остальные чисты")
            ok(await pg.locator("#isbn").get_attribute("aria-invalid") == "true", "и поле помечено aria-invalid")
            await pg.fill("#isbn", "9780306406157"); await pg.click("button[type=submit]"); await pg.wait_for_selector("#isbn-error:has-text('уже есть')")
            ok(True, "409: «ISBN уже есть» на поле ISBN"); await pg.screenshot(path=str(out / "04-form-409.png"))
            await pg.fill("#isbn", "9783161484100"); await pg.fill("#title", "Ошибка сервера"); await pg.click("button[type=submit]")
            await pg.wait_for_selector("form > [role=alert]"); ok("500" in await pg.inner_text("form > [role=alert]"), "5xx: общая ошибка формы, поля не затронуты")
            # ---- блокировка и двойная отправка ----
            await pg.fill("#title", "Новая книга"); state["delay"] = 1.0; posts.clear()
            await pg.locator("button[type=submit]").dblclick(); await pg.evaluate("document.querySelector('form').requestSubmit()"); await pg.wait_for_timeout(150)
            ok(await pg.locator("button[type=submit]").is_disabled(), "кнопка заблокирована на время отправки")
            await pg.wait_for_url("**/books/*"); state["delay"] = 0
            ok(len([x for x in posts if x[0] == "POST"]) == 1, f"ровно один POST при двойном клике и повторной отправке (двойного создания нет): {len(posts)}")
            await pg.wait_for_selector("article.book"); ok("Новая книга" in await pg.inner_text("h1") and "9783161484100" in await pg.inner_text("main"), "после успеха — переход на созданную запись")
            # ---- редактирование ----
            await pg.goto(B + "/books/1/edit"); await pg.wait_for_selector("#title")
            ok(await pg.input_value("#title") == "Тестовая книга" and await pg.input_value("#year") == "1999" and await pg.input_value("#genre") == "science", "режим edit: поля предзаполнены")
            await pg.fill("#title", "Переименована"); await pg.click("button[type=submit]"); await pg.wait_for_selector("article.book")
            ok("Переименована" in await pg.inner_text("h1") and pg.url.endswith("/books/1"), "сохранение → страница записи с новыми данными")
            await pg.goto(B + "/books/OL1W/edit"); await pg.wait_for_selector("#title")
            ok(await pg.input_value("#title") == "Тестовая книга" and "создаст собственную запись" in await pg.inner_text("main"), "правка книги Open Library: предзаполнение + пояснение")
            await pg.goto(B + "/books/999/edit"); await pg.wait_for_selector("[role=alert]"); ok("404" in await pg.inner_text("[role=alert]"), "edit несуществующей записи → 404")
            # ---- доступность и прочее ----
            ok(not pg.logs, f"консоль без ошибок и предупреждений React: {pg.logs}")
            for w in (375, 768, 1440):
                await pg.set_viewport_size({"width": w, "height": 900}); await pg.goto(B + "/books/new"); await pg.wait_for_selector("#title")
                ok(await pg.evaluate("document.documentElement.scrollWidth") <= w, f"форма без горизонтальной прокрутки на {w}")
            await b.close()
    finally:
        web.terminate(); api.terminate()
    print("FAILED:", fails) if fails else print("ALL OK"); return 1 if fails else 0
sys.exit(asyncio.run(main()))
