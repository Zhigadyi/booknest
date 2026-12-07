# BookNest

Электронная библиотека — сквозной учебный проект. Каждая ЛР сдаётся отдельным PR из ветки `lab-N/<тема>` в `main`.

| ЛР | Тема | Ветка |
|----|------|-------|
| 1 | Семантический HTML5 | `lab-1/markup` |
| 2 | Адаптивный CSS, токены | `lab-2/styles` |
| 3 | JS-каталог с фильтрами | `lab-3/js-app` |
| 4 | Интеграция с REST API (Open Library) | `lab-4/api` |
| 5 | React + Vite + TypeScript (`client/`) | `lab-5/react` |
| 6 | Хуки и Context (A), маршруты и формы (B) | `lab-6a/hooks`, `lab-6b/router-forms` |

## Запуск
ES-модули не работают при открытии файла двойным кликом — нужен http-сервер:

```
node scripts/serve.mjs        # или: npm start  → http://localhost:5173
python3 -m http.server 8000   # альтернатива без Node
```

## Проверки
```
npm test                       # юнит-тесты lib/ (node:test)
eslint .                       # линтер, конфиг eslint.config.js
python3 tools/check_html.py    # требования ЛР 1
python3 tools/check_css.py     # требования ЛР 2
python3 tools/e2e_lab4.py      # браузерные сценарии ЛР 4 на моках (нужен playwright)
```

## Структура (ЛР 3–4)
```
src/config.js       URL API, лимиты, жанры, сортировки (одно место)
src/api/client.js   fetch, ApiError, таймаут, отмена
src/api/books.js    searchBooks, getBookDetails
src/lib/            чистые функции и debounce (без DOM и сети)
src/ui/             render(state) каталога, dom-хелперы
src/main.js         state, события, load() с отменой
src/book-page.js    страница деталей (book.html?id=OL…W)
```
