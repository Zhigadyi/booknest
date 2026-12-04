# ЛР 4. Интеграция с Open Library REST API

## Что сделано
- `src/api/client.js`: единственный `fetch` в проекте; базовый URL в `config.js`; query через `URLSearchParams`; проверка `response.ok`; класс `ApiError` (`status`, `kind`: network / timeout / http / parse); таймаут 10 с; отмена (`AbortError`) пробрасывается как есть и не считается ошибкой интерфейса.
- `src/api/books.js`: `searchBooks` (пагинация по 20, жанр/сортировка/«полный текст» → q и sort), `getBookDetails` (`Promise.all` для работы и рейтинга; авторы через `Promise.allSettled`, частичный сбой не ломает страницу).
- Состояние интерфейса вычисляется функцией `viewStatus` из `loading/error/books/query` — на экране всегда ровно одно из loading | success | empty | error.
- Debounce 350 мс, минимум 2 символа; новый запрос отменяет предыдущий через `AbortController`; `loading` снимается в `finally`.
- Сообщения различаются: нет сети, таймаут, 404, 4xx, 429, 5xx, некорректный JSON; кнопка «Повторить».
- Пагинация с блокировкой кнопок на границах; страница деталей `book.html?id=OL…W` (404 без кнопки повтора).
- Список желаемого остаётся в localStorage (хранится снимок книги: id, title, author, year), ключ `booknest:v2`.
- ESLint запрещает `fetch` вне `src/api/` и `innerHTML` везде.

## Как проверить
```
node scripts/serve.mjs                  # http://localhost:5173
npm test && eslint .
python3 tools/e2e_lab4.py               # браузерные сценарии на мок-ответах
```
Режимы вручную: DevTools → Network → Slow 4G / Offline; «неверный URL» — `index.html?api=https://openlibrary.org/wrong`.

## Скриншоты (docs/lab4/)
01-normal, 02-slow-4g-loading, 03-offline, 04-bad-url, 05-empty, 06-details.

## ⚠ Честно о проверке
Настоящий Open Library из среды разработки недоступен, поэтому скриншоты и сценарии сняты на **мок-ответах** (формат полей — по документации API). Перед сдачей: прогнать приложение с реальным API, снять 4 скриншота режимов из DevTools, выполнить 3 запроса в Thunder Client и пересохранить `api-collection.json` (сейчас составлен вручную).

## Самопроверка по критериям
- [x] Функционал: 4 состояния, debounce, отмена, пагинация, детали
- [x] Техтребования: слой API изолирован, ApiError, finally, Promise.all
- [x] Код и Git: ветка `lab-4/api`
- [ ] Защита: показать в Network `canceled` при быстром вводе; объяснить, почему fetch не бросает исключение на 404

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
