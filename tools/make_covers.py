"""Генерирует учебные SVG-обложки в images/. Запуск: python3 tools/make_covers.py"""
from pathlib import Path
from xml.sax.saxutils import escape

BOOKS = [
    ("master-i-margarita", "Мастер и Маргарита", "М. Булгаков", "#35513e"),
    ("1984", "1984", "Дж. Оруэлл", "#2c4a5e"),
    ("kratkaya-istoriya-vremeni", "Краткая история времени", "С. Хокинг", "#a9752f"),
    ("vostochny-ekspress", "Убийство в Восточном экспрессе", "А. Кристи", "#af3b2c"),
    ("dvenadtsat", "Двенадцать", "А. Блок", "#223528"),
    ("solyaris", "Солярис", "С. Лем", "#5b4a7a"),
]


def wrap(text, limit=13):
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if len(candidate) > limit and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + [line]


out = Path(__file__).resolve().parent.parent / "images"
out.mkdir(exist_ok=True)
for slug, title, author, color in BOOKS:
    lines = wrap(title)
    tspans = "".join(
        f'<tspan x="100" dy="{0 if i == 0 else 30}">{escape(line)}</tspan>' for i, line in enumerate(lines)
    )
    start_y = 120 - 15 * (len(lines) - 1)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300" width="200" height="300">
  <rect width="200" height="300" fill="{color}"/>
  <rect width="14" height="300" fill="#000" opacity="0.18"/>
  <rect x="30" y="40" width="140" height="2" fill="#fff" opacity="0.6"/>
  <text x="100" y="{start_y}" fill="#fff" font-family="Georgia, serif" font-size="24" font-weight="bold" text-anchor="middle">{tspans}</text>
  <rect x="30" y="250" width="140" height="2" fill="#fff" opacity="0.6"/>
  <text x="100" y="278" fill="#fff" font-family="Arial, sans-serif" font-size="15" text-anchor="middle">{escape(author)}</text>
</svg>
"""
    (out / f"{slug}.svg").write_text(svg, encoding="utf-8")
print("covers:", len(BOOKS))
