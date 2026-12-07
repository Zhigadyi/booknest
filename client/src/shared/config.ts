import type { GenreId, SortId } from './types';

// Собственный backend BookNest (ЛР 7+). В разработке /api проксируется Vite на localhost:8000
export const LIBRARY_API = '/api/v1';
export const GENRE_IDS = ['fiction', 'science_fiction', 'detective', 'poetry', 'science'] as const;

// ?api=... — только для отладки (демонстрация «неверного URL»)
const override = new URLSearchParams(typeof window === 'undefined' ? '' : window.location.search).get('api');

export const API_BASE: string = override ?? 'https://openlibrary.org';
export const COVERS_BASE = 'https://covers.openlibrary.org';
export const PAGE_SIZE = 20;
export const MIN_QUERY = 2;
export const DEBOUNCE_MS = 350;
export const TIMEOUT_MS = 10_000;

export interface GenreOption {
  id: Exclude<GenreId, ''>;
  label: string;
  subject: string;
}
export interface SortOption {
  id: SortId;
  label: string;
}

export const GENRES: readonly GenreOption[] = [
  { id: 'fiction', label: 'Роман, проза', subject: 'fiction' },
  { id: 'science_fiction', label: 'Фантастика', subject: 'science fiction' },
  { id: 'detective', label: 'Детектив', subject: 'detective and mystery stories' },
  { id: 'poetry', label: 'Поэзия', subject: 'poetry' },
  { id: 'science', label: 'Наука', subject: 'science' },
];

export const SORTS: readonly SortOption[] = [
  { id: '', label: 'По релевантности' },
  { id: 'new', label: 'Сначала новые' },
  { id: 'rating', label: 'По рейтингу' },
];
