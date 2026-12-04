// Все настройки в одном месте. ?api=... — только для отладки (демонстрация «неверного URL»)
const override = new URLSearchParams(globalThis.location?.search ?? '').get('api');

export const API_BASE = override || 'https://openlibrary.org';
export const COVERS_BASE = 'https://covers.openlibrary.org';
export const PAGE_SIZE = 20;
export const MIN_QUERY = 2;
export const DEBOUNCE_MS = 350;
export const TIMEOUT_MS = 10000;

// subject — значение для поиска Open Library (subject:"...")
export const GENRES = [
  { id: 'fiction', label: 'Роман, проза', subject: 'fiction' },
  { id: 'science_fiction', label: 'Фантастика', subject: 'science fiction' },
  { id: 'detective', label: 'Детектив', subject: 'detective and mystery stories' },
  { id: 'poetry', label: 'Поэзия', subject: 'poetry' },
  { id: 'science', label: 'Наука', subject: 'science' },
];

export const SORTS = [
  { id: '', label: 'По релевантности' },
  { id: 'new', label: 'Сначала новые' },
  { id: 'rating', label: 'По рейтингу' },
];
