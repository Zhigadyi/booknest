# Дерево компонентов и владельцы состояния (ЛР 5)

```
ErrorBoundary                  — граница ошибок рендера (class, единственный)
└─ App                         ★ ВЛАДЕЛЕЦ: filters, page, wishlist (+ derived: wishedIds, status, pages)
   ├─ Header                   (wishCount) ── Badge
   ├─ FiltersPanel             (filters, loading, canReset, onChange, onReset) ── Button, Spinner
   ├─ ResultsView              (status, books, total, page, error, …) — выбирает ОДИН блок:
   │   ├─ Spinner              loading
   │   ├─ ErrorBox ── Button   error («Повторить»)
   │   ├─ BookList ── BookCard ── Badge, Button     success
   │   │   └─ Pager ── Button
   │   └─ EmptyState ── Button empty (подсказка / «ничего не найдено»)
   └─ WishlistPanel            (items, onRemove) ── Badge, EmptyState, Button
```

## Кто чем владеет

| Данные | Владелец | Почему именно он |
|--------|----------|------------------|
| `filters` (query, genre, onlyFulltext, sort) | `App` | Читают три ветки: форма пишет, `useBookSearch` запрашивает, `ResultsView` решает про пустое состояние и сброс |
| `page` | `App` | Меняют `Pager` и сброс фильтров; при смене фильтров сбрасывается в 1 в одном обработчике |
| `wishlist` | `App` | Нужен карточкам (кнопка «в списке»), шапке (счётчик) и панели списка; единственный источник правды |
| результат запроса (`books`, `total`, `error`, `loading`) | хук `useBookSearch` | Жизненный цикл запроса (отмена, очистка) — не дело компонентов; `loading` не хранится, а выводится: «ответ для текущего ключа ещё не получен» |
| `debouncedQuery` | хук `useDebouncedValue` внутри `App` | Задержка — деталь ввода, а не данных |
| `hasError` в `ErrorBoundary` | сам `ErrorBoundary` | Локальное состояние, наружу не нужно |

Вычисляется при рендере и **не хранится**: `wishedIds`, `status`, `pages`, `canReset`, счётчики.

## Типы компонентов

- **Презентационные (без состояния и эффектов), 11 штук:** Button, Badge, Spinner, EmptyState, ErrorBox, BookCard, BookList, Pager, FiltersPanel (управляемая форма), WishlistPanel, Header, ResultsView.
- **С состоянием:** App (владелец), ErrorBoundary (флаг ошибки).

## Переиспользование

| Элемент | Где применён |
|---------|--------------|
| Button | BookCard, Pager, FiltersPanel, WishlistPanel, ErrorBox, ResultsView |
| Badge | BookCard (рейтинг, «Полный текст»), Header (счётчик), WishlistPanel (счётчик) |
| Spinner | ResultsView (загрузка), FiltersPanel (индикатор у поля) |
| EmptyState | ResultsView (2 варианта), WishlistPanel |
| ErrorBox | ResultsView (ошибка запроса), ErrorBoundary (сбой рендера) |

> Примечание: схема описывает итоговую структуру; при защите будь готов объяснить,
> почему состояние поднято именно в `App`, а не в `FiltersPanel` (его читают и результаты, и шапка).
