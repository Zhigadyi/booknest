# BookNest

Электронная библиотека — сквозной учебный проект. Каждая ЛР сдаётся отдельным PR из ветки `lab-N/<тема>` в `main`.

| ЛР | Тема | Ветка |
|----|------|-------|
| 1 | Семантический HTML5 | `lab-1/markup` |
| 2 | Адаптивный CSS, токены | `lab-2/styles` |
| 3 | JS-каталог с фильтрами | `lab-3/js-app` |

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
python3 tools/e2e_lab3.py      # браузерные сценарии ЛР 3 (нужен playwright)
```

## Структура ЛР 3
```
src/data/books.js   40 книг, 5 жанров
src/lib/books.js    чистые функции: фильтр, сортировка, toggleWish, sanitizeSaved
src/storage.js      localStorage (try/catch)
src/ui/render.js    единственная render(state, refs)
src/main.js         state, события (форма — одно событие, клики — делегирование)
```
