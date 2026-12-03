# ЛР 1. Семантический интерфейс BookNest (HTML5)

## Что сделано
- Три страницы без CSS: `index.html` (каталог, форма поиска, 6 карточек), `book.html` (карточка книги, `dl`, отзывы), `loan.html` (форма выдачи).
- Только семантическая разметка: `header`, `nav`, `main`, `article`, `section`, `aside`, `figure`/`figcaption`, `time`, `dl`, `form`/`fieldset`/`legend`.
- Один `h1` на страницу, заголовки без пропуска уровней, у каждого `label` есть `for`, у полей — `name`.
- Изображения с `alt`, `width`, `height`; навигация и ссылка «К содержимому» работают между страницами.
- Никаких `style`, презентационных атрибутов и устаревших тегов.

## Как проверить
```
python3 tools/check_html.py     # автопроверка требований
python3 tools/shots.py docs/lab1  # скриншоты
python3 -m http.server 8000      # открыть http://localhost:8000
```

## Скриншоты
`docs/lab1/index.png`, `docs/lab1/book.png`, `docs/lab1/loan.png`

## Самопроверка по критериям
- [x] Функциональные требования: три страницы, связаны ссылками
- [x] Технические требования: семантика, формы, доступность; `tools/check_html.py` — без замечаний
- [x] Качество кода и Git: ≥5 осмысленных коммитов, ветка `lab-1/markup`
- [ ] Защита: подготовиться объяснить выбор тегов (`article` vs `section`, `dl`, `time`)
- ⚠ Официальный W3C-валидатор в среде разработки недоступен — прогнать на validator.w3.org перед сдачей и приложить результат.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
