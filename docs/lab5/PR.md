# ЛР 5. Каталог на React + Vite + TypeScript

## Что сделано
- Проект `client/` (Vite, `react-ts`), стили ЛР 2 перенесены без переписывания; в `components.css` добавлены классы Badge/Spinner.
- 13 компонентов: Button, Badge, Spinner, EmptyState, ErrorBox, ErrorBoundary, BookCard, BookList, Pager, FiltersPanel, WishlistPanel, Header, ResultsView + App. Все файлы ≤ 91 строки.
- Состояние поднято в `App` (filters, page, wishlist); запрос — в хуке `useBookSearch` (отмена в cleanup, `loading` выводится из ключа запроса, а не хранится флагом); debounce — `useDebouncedValue`.
- Типы: `types.ts`, union-типы `GenreId | SortId | ErrorKind | ViewStatus`; `any` нет; `strict` + `noUncheckedIndexedAccess`.
- Производные данные вычисляются при рендере; обновления только иммутабельные (`toggleWish` возвращает новый массив).
- Паритет с ЛР 4: поиск, жанр, «полный текст», сортировка, пагинация, 4 состояния, сообщения по типу ошибки, список желаемого в localStorage.

## Как проверить
```
cd client && npm install && npm run build && npm run lint && npm run dev
```

## ⚠ Честно о проверке
- `npm install` из среды разработки недоступен, поэтому **`npm run build` и `npm run lint` там не запускались**. Что проверено: типы — `tsc --strict` с локальной заглушкой React-типов (`tools/types-stub`); поведение — сборка esbuild + 28 сценариев Chromium на мок-ответах Open Library (`tools/e2e_lab5.py`), в консоли нет ошибок и предупреждений React (development-режим, StrictMode).
- Перед сдачей: выполнить `npm run build` и `npm run lint`, поправить возможные замечания, снять **скриншот дерева в React DevTools** (приложить в `docs/lab5/`).
- Страницы деталей пока нет (в ЛР 6 появится маршрутизация): заголовок карточки ведёт на страницу книги в Open Library.
- `docs/lab5/components.md` написан вместе с кодом, а не до него — на защите лучше не утверждать обратное.

## Самопроверка
- [x] Паритет функциональности, ≥8 компонентов (≥5 презентационных), Button/Badge/Spinner/EmptyState/ErrorBox применены ≥2 раз
- [ ] `npm run build` и ESLint без замечаний — проверить локально
- [ ] Защита: почему состояние в `App`; почему `loading` не хранится; зачем cleanup в эффекте

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
