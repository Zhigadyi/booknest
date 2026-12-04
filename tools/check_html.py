"""Автопроверки требований ЛР 1 (замена W3C-валидатору, который недоступен офлайн).
Запуск: python3 tools/check_html.py"""
import re, sys
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "book.html", "loan.html"]
BAD_ATTRS = {"style", "align", "bgcolor", "border", "color", "face", "width_px"}
BAD_TAGS = {"font", "center", "b", "i", "u", "big", "small", "br", "table"}
errors = []

def err(page, msg): errors.append(f"{page}: {msg}")

for page in PAGES:
    raw = (ROOT / page).read_text(encoding="utf-8")
    s = BeautifulSoup(raw, "html.parser")
    if not raw.lstrip().lower().startswith("<!doctype html>"): err(page, "нет <!DOCTYPE html>")
    html = s.find("html")
    if not html or not html.get("lang"): err(page, "нет lang у <html>")
    if not s.find("meta", charset=True): err(page, "нет meta charset")
    if not s.find("meta", attrs={"name": "viewport"}): err(page, "нет meta viewport")
    if not s.title or not s.title.get_text(strip=True): err(page, "нет <title>")
    dynamic = s.find(attrs={"data-ref": "content"}) is not None  # содержимое строит JS
    if not dynamic and len(s.find_all("h1")) != 1: err(page, "должен быть ровно один h1")
    # иерархия заголовков без пропусков
    prev = 0
    for h in s.find_all(re.compile(r"^h[1-6]$")):
        lvl = int(h.name[1])
        if prev and lvl > prev + 1: err(page, f"пропуск уровня заголовков: h{prev} -> h{lvl}")
        prev = lvl
    for tag in ["header", "nav", "main", "footer"]:
        if not s.find(tag): err(page, f"нет <{tag}>")
    if len(s.find_all("main")) != 1: err(page, "main должен быть один")
    for img in s.find_all("img"):
        if not img.get("alt"): err(page, f"img без alt: {img.get('src')}")
        if not (img.get("width") and img.get("height")): err(page, f"img без width/height: {img.get('src')}")
        if not (ROOT / img["src"]).exists(): err(page, f"нет файла {img['src']}")
    ids = [e["id"] for e in s.find_all(id=True)]
    for i in set(ids):
        if ids.count(i) > 1: err(page, f"дубль id={i}")
    for lab in s.find_all("label"):
        if lab.get("for") not in ids: err(page, f"label for={lab.get('for')} без элемента")
    for el in s.find_all(["input", "select", "textarea"]):
        if el.get("type") in ("submit", "reset", "hidden"): continue
        if not el.get("name"): err(page, f"поле без name: {el.get('id')}")
        if not s.find("label", attrs={"for": el.get("id")}): err(page, f"поле без label: {el.get('id')}")
    for f in s.find_all("form"):
        if not f.get("action") or not f.get("method"): err(page, "form без action/method")
    for el in s.find_all(True):
        for a in BAD_ATTRS & set(el.attrs): err(page, f"презентационный атрибут {a} у <{el.name}>")
        if el.name in BAD_TAGS: err(page, f"устаревший/презентационный тег <{el.name}>")
    if s.find("style"): err(page, "встроенный <style> запрещён, CSS только в styles/*.css")
    for t in s.find_all("time"):
        if not t.get("datetime"): err(page, "time без datetime")
    for a in s.find_all("a", href=True):
        h = a["href"]
        if h.startswith("#"):
            if h[1:] not in ids: err(page, f"битый якорь {h}")
        elif not h.startswith(("http", "mailto:")) and not (ROOT / h.split("#")[0]).exists():
            err(page, f"битая ссылка {h}")
        if not a.get_text(strip=True): err(page, f"пустая ссылка {h}")
    for a in s.find_all("a"):
        if a.get_text(strip=True).lower() in ("тут", "здесь", "ссылка", "click here"): err(page, "неинформативный текст ссылки")

# обязательные семантические элементы на всём сайте
alltext = "".join((ROOT / p).read_text(encoding="utf-8") for p in PAGES)
alltext += "".join(f.read_text(encoding="utf-8").replace("el('", "<").replace("el(\"", "<") for f in (ROOT / "src").rglob("*.js"))
for tag in ["article", "section", "aside", "figure", "figcaption", "time", "dl", "form", "fieldset", "legend"]:
    if f"<{tag}" not in alltext: errors.append(f"нигде не использован <{tag}>")

if errors:
    print("\n".join(errors)); sys.exit(1)
print(f"OK: {len(PAGES)} страницы, замечаний нет")
