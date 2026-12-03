"""Автопроверки требований ЛР 2. Запуск: python3 tools/check_css.py"""
import re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
files = {n: (root/"styles"/f"{n}.css").read_text(encoding="utf-8") for n in ["tokens","base","layout","components"]}
allcss = "\n".join(files.values()); errs = []
tokens = set(re.findall(r"^\s*(--[\w-]+):", files["tokens"], re.M))
if len(tokens) < 14: errs.append(f"токенов {len(tokens)} < 14")
for m in set(re.findall(r"var\((--[\w-]+)", allcss)):
    if m not in tokens: errs.append(f"var({m}) не объявлен")
if "!important" in allcss: errs.append("!important")
sels = re.findall(r"([^{}]+)\{", re.sub(r"/\*.*?\*/", "", allcss, flags=re.S))
for s in sels:
    if s.strip().startswith("@"): continue
    if re.search(r"#[A-Za-z_-]", s): errs.append(f"id-селектор: {s.strip()}")
    if re.search(r"\.[a-z]+_[a-z]", s): errs.append(f"не БЭМ: {s.strip()}")
medias = re.findall(r"@media[^{]+", allcss)
if len(medias) > 3: errs.append(f"media queries: {len(medias)} > 3")
if not any("prefers-color-scheme: dark" in m for m in medias): errs.append("нет тёмной темы")
if not any("prefers-reduced-motion" in m for m in medias): errs.append("нет reduced-motion")
if ":focus-visible" not in allcss: errs.append("нет :focus-visible")
if any("max-width" in m for m in medias): errs.append("не mobile-first: max-width в media")
# цвета-литералы только в tokens.css
for n in ["base","layout","components"]:
    if re.search(r"#[0-9a-fA-F]{3,8}\b|rgb\(", re.sub(r"/\*.*?\*/","",files[n], flags=re.S)): errs.append(f"сырой цвет в {n}.css")
# фиксированные ширины в px у width/height
for m in re.findall(r"(?<![-\w])(?:width|height)\s*:\s*[\d.]+px", allcss): errs.append(f"фикс. ширина: {m}")
print("\n".join(errs) if errs else f"OK: токенов {len(tokens)}, media {len(medias)}")
sys.exit(1 if errs else 0)
