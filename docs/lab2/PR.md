# ЛР 2. Адаптивная вёрстка и дизайн-токены (CSS3)

## Что сделано
- `styles/tokens.css` (26 токенов: цвета, отступы, шрифты, радиус, тень), `base.css`, `layout.css`, `components.css`.
- Mobile-first: базовые стили для телефона, одна точка перехода `@media (min-width: 48rem)`; колонки карточек — `grid auto-fill minmax`, контейнер `max-width`.
- Тёмная тема через `prefers-color-scheme: dark` (переопределены только токены).
- `:focus-visible`, `prefers-reduced-motion`, ссылка «Перейти к содержимому».
- БЭМ-классы; без `!important`, id-селекторов, фиксированных px-ширин; отступы между сиблингами — через `gap`.
- Нет горизонтальной прокрутки на 320, 375, 768, 1440 px (проверено Playwright).

## Как проверить
```
python3 tools/check_css.py && python3 tools/check_html.py
python3 tools/shots2.py   # скриншоты + проверка прокрутки
```

## Скриншоты
`docs/lab2/`: 3 страницы × 375/768/1440 (светлая), плюс тёмная тема каталога на трёх ширинах.

## Самопроверка
- [x] Функционал: три страницы, три ширины, тёмная тема
- [x] Техтребования: токены ≥14, ≤3 media (768 + dark + reduced-motion)
- [x] Код и Git: ветка `lab-2/styles`, осмысленные коммиты
- [ ] Защита: объяснить mobile-first, auto-fill grid, токены

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
