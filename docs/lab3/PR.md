# ЛР 3. JavaScript-каталог с фильтрами

## Что сделано
- Данные: `src/data/books.js` — 40 книг, 5 жанров, поля id/title/author/year/genre/rating/available.
- `src/lib/books.js` — чистые функции (filterBooks, sortBooks, selectBooks, toggleWish, sanitizeSaved); не мутируют аргументы и не трогают DOM (запрещено правилом ESLint и проверено тестом на замороженных данных).
- Один объект `state` и одна `render(state, refs)` в `src/ui/render.js`; весь вывод — через `textContent`, `innerHTML` запрещён правилом линтера.
- Фильтры (поиск, жанр, «только доступные», сортировка) — одно делегированное событие на форме; `preventDefault` у submit.
- «Хочу прочитать» с `aria-pressed`, раздел «Мой список» и счётчик в шапке, удаление, сброс фильтров, пустое состояние с подсказкой.
- Состояние (список + фильтры) в localStorage; чтение защищено `try/catch` и `sanitizeSaved`.

## Как проверить
```
node scripts/serve.mjs   # http://localhost:5173
npm test && eslint .
python3 tools/e2e_lab3.py
```

## Скриншоты
`docs/lab3/01-catalog.png` … `05-mobile.png`

## Самопроверка по критериям
- [x] Функционал: все фильтры в комбинации, сохранение после перезагрузки
- [x] Техтребования: ESM ≥4 файлов, один state/render, lib без DOM, делегирование, textContent, ESLint без замечаний, консоль чистая
- [x] Код и Git: ветка `lab-3/js-app`, атомарные коммиты
- [ ] Защита: объяснить event.target и closest, поток данных state → render, почему sort() на копии
- ⚠ ESLint-конфиг курса мне не выдан — использована собственная конфигурация; перед сдачей прогони выданную.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
