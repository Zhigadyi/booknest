import type { GenreId, SortId } from './types';

// Адрес API берётся из окружения (VITE_API_BASE, см. .env.example). По умолчанию — относительный путь: в разработке его
// проксирует Vite (vite.config.ts), в продакшене — веб-сервер; поэтому нет ни кросс-доменных запросов, ни CORS-настроек.
const env = (import.meta as { env?: Record<string, string | undefined> }).env ?? {};
export const LIBRARY_API: string = env.VITE_API_BASE || '/api/v1';
export const GENRE_IDS = ['fiction', 'science_fiction', 'detective', 'poetry', 'science'] as const;

export const PAGE_SIZE = 12;
export const DEBOUNCE_MS = 350;
export const TIMEOUT_MS = 10_000;

export interface GenreOption {
  id: Exclude<GenreId, ''>;
  label: string;
}
export interface SortOption {
  id: SortId;
  label: string;
}

export const GENRES: readonly GenreOption[] = [
  { id: 'fiction', label: 'Роман, проза' },
  { id: 'science_fiction', label: 'Фантастика' },
  { id: 'detective', label: 'Детектив' },
  { id: 'poetry', label: 'Поэзия' },
  { id: 'science', label: 'Наука' },
];

// Значения id — это допустимые поля сортировки backend (минус — по убыванию)
export const SORTS: readonly SortOption[] = [
  { id: '', label: 'По добавлению' },
  { id: 'title', label: 'По названию' },
  { id: '-year', label: 'Сначала новые' },
  { id: 'year', label: 'Сначала старые' },
];
