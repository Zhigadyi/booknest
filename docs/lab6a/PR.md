# ЛР 6, часть A: хуки, слой API, Context

## Что сделано
- `hooks/useFetch<T>(fetcher | null)`: универсальный хук запроса. Отмена в cleanup эффекта; `loading` выводится из «ответ для текущего fetcher ещё не пришёл», поэтому не зависает; устаревшие ответы отбрасываются.
- `hooks/useBooks(params)` поверх `useFetch` (заменил `useBookSearch`); `useDebouncedValue` — из ЛР 5.
- Компоненты не вызывают `fetch` (ESLint-правило + grep); весь доступ к сети — `api/`. Общие заголовки запросов добавляются в одном месте (`DEFAULT_HEADERS` в `api/client.ts`).
- `ThemeContext` (переключатель, сохранение в localStorage, `data-theme` + учёт `prefers-color-scheme`) и `AuthContext` (заглушка: вход/выход без сервера). Context — только для темы и пользователя.
- `AccountBar` в шапке подписан на оба контекста.

## Проверка
```
tools/build_client_check.sh
python3 tools/e2e_lab5.py     # паритет каталога — проходит после рефакторинга
python3 tools/e2e_lab6a.py    # тема, вход/выход, useFetch
```
⚠ `npm run build` и `npm run lint` в среде разработки не запускались (нет доступа к npm) — выполнить локально.

## Самопроверка
- [x] fetch только в `api/`; ≥2 собственных хука; эффекты с cleanup
- [ ] Защита: почему fetcher должен быть в `useCallback`; почему loading выводится, а не хранится

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
