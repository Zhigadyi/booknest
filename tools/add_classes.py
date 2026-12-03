"""Однократно проставляет БЭМ-классы в разметку ЛР 1 и подключает CSS (ЛР 2)."""
import re
from pathlib import Path
root = Path(__file__).resolve().parent.parent
LINKS = '''  <title>'''
CSS = ''.join(f'  <link rel="stylesheet" href="styles/{n}.css">\n' for n in ["tokens", "base", "layout", "components"])
for page in ["index.html", "book.html", "loan.html"]:
    t = (root / page).read_text(encoding="utf-8")
    t = t.replace("</head>", CSS + "</head>", 1)
    t = t.replace('<a href="#main">', '<a class="skip-link" href="#main">')
    t = t.replace("<header>", '<header class="site-header">').replace("<footer>", '<footer class="site-footer">')
    t = t.replace('<p><a href="index.html">BookNest</a></p>', '<p class="site-header__brand"><a href="index.html">BookNest</a></p>')
    def nav(m):
        s = m.group(0)
        s = s.replace("<nav ", '<nav class="nav" ', 1).replace("<ul>", '<ul class="nav__list">').replace("<li>", '<li class="nav__item">')
        return s.replace("<a href", '<a class="nav__link" href').replace("<li class=\"nav__item\"><a class=\"nav__link\" href", "<li class=\"nav__item\"><a class=\"nav__link\" href")
    t = re.sub(r'<nav aria-label="(Основное|Нижнее) меню">.*?</nav>', nav, t, flags=re.S)
    t = t.replace('<main id="main">', '<main class="page" id="main">')
    t = t.replace("<section aria-labelledby", '<section class="section" aria-labelledby')
    t = t.replace("<aside aria-labelledby", '<aside class="aside" aria-labelledby')
    t = re.sub(r'<h2 id=', '<h2 class="section__title" id=', t)
    # формы
    t = t.replace("<form ", '<form class="form" ')
    t = t.replace("<fieldset>", '<fieldset class="form__group">').replace("<legend>", '<legend class="form__legend">')
    t = re.sub(r'<p>(\n\s+)<label', r'<p class="form__row">\1<label', t)
    t = re.sub(r'<p>(\n\s+)<input', r'<p class="form__row form__row--inline">\1<input', t)
    t = re.sub(r'<p>(\n\s+)<button', r'<p class="form__actions">\1<button', t)
    t = re.sub(r'<(input|select|textarea) ', r'<\1 class="form__control" ', t)
    t = re.sub(r'<input class="form__control" (id="[^"]+" name="[^"]+" type="(?:checkbox|radio)")', r'<input \1', t)
    t = t.replace('<button type="submit">', '<button class="button" type="submit">').replace('<button type="reset">', '<button class="button button--secondary" type="reset">')
    t = t.replace('<label for=', '<label for=')  # метки без класса: стилизуются через контекст
    if page == "index.html":
        t = t.replace("<article>", '<article class="card">').replace("<figure>", '<figure class="card__cover">')
        t = t.replace("<img ", '<img class="card__img" ').replace("<h3><a", '<h3 class="card__title"><a')
        t = re.sub(r'(<h3 class="card__title">.*?</h3>\n\s+)<p>', r'\1<p class="card__meta">', t, flags=re.S)
        t = t.replace("<p>Найдено книг: 6</p>\n", '<p>Найдено книг: 6</p>\n\n      <div class="grid">\n', 1)
        t = t.replace("      </article>\n    </section>\n\n    <aside", "      </article>\n      </div>\n    </section>\n\n    <aside", 1)
    if page == "book.html":
        t = t.replace("    <article>\n      <h1>", '    <article class="book">\n      <h1 class="book__title">', 1)
        t = t.replace("<figure>", '<figure class="book__cover">').replace("<dl>", '<dl class="book__facts">')
        t = t.replace('      <section class="section" aria-labelledby="about-title">', '      <div class="book__body">\n      <section class="section" aria-labelledby="about-title">', 1)
        t = t.replace("        </article>\n      </section>\n    </article>", "        </article>\n      </section>\n      </div>\n    </article>", 1)
        t = t.replace("        <article>", '        <article class="review">')
    (root / page).write_text(t, encoding="utf-8")
