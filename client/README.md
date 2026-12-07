# BookNest — React-клиент (ЛР 5)

```
npm install
npm run dev       # http://localhost:5173
npm run build     # tsc -b && vite build
npm run lint
npm test          # логика на node:test + tsx
```

Собственный API (заглушка до ЛР 7): `node ../server-stub/server.mjs` — Vite проксирует `/api` на :8000.

Структура по слоям: `app → pages → features → shared`, `api` (зависит только от `shared`).
`tsconfig.check.json` — вспомогательный конфиг для проверки типов без npm (с заглушками из `../tools/types-stub`).
Схема дерева компонентов ЛР 5 — `../docs/lab5/components.md`.
