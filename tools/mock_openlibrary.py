"""Мок-ответы Open Library для браузерных проверок (настоящий API из песочницы недоступен)."""
import asyncio, json, re
from urllib.parse import urlparse, parse_qs

seen = []; mode = {"fail": None, "delay": 0}
PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cfc000000301010018dd8db00000000049454e44ae426082")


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

