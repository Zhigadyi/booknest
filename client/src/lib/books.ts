// Чистые функции: не мутируют аргументы, не знают о React, DOM и сети.
import { GENRES, MIN_QUERY, PAGE_SIZE, SORTS } from '../config';
import type { Book, ErrorText, Filters, ViewStatus, WishItem } from '../types';
import type { ApiError } from '../api/client';

export const DEFAULT_FILTERS: Filters = { query: '', genre: '', onlyFulltext: false, sort: '' };

export const isValidQuery = (query: string): boolean => query.trim().length >= MIN_QUERY;
export const totalPages = (total: number): number => Math.max(1, Math.ceil(total / PAGE_SIZE));

export function hasActiveFilters(filters: Filters): boolean {
  return (
    filters.query.trim() !== '' ||
    filters.genre !== DEFAULT_FILTERS.genre ||
    filters.onlyFulltext !== DEFAULT_FILTERS.onlyFulltext ||
    filters.sort !== DEFAULT_FILTERS.sort
  );
}

export function viewStatus(loading: boolean, error: ApiError | null, books: readonly Book[], query: string): ViewStatus {
  if (loading) return 'loading';
  if (error) return 'error';
  return isValidQuery(query) && books.length > 0 ? 'success' : 'empty';
}

export const isWished = (wishlist: readonly WishItem[], id: string): boolean => wishlist.some((item) => item.id === id);

// Возвращает новый массив — исходный не меняется
export function toggleWish(wishlist: readonly WishItem[], book: WishItem): WishItem[] {
  if (isWished(wishlist, book.id)) return wishlist.filter((item) => item.id !== book.id);
  return [...wishlist, { id: book.id, title: book.title, author: book.author, year: book.year }];
}

export function errorText(error: ApiError): ErrorText {
  if (error.kind === 'network') return { title: 'Нет соединения', hint: 'Проверьте подключение к интернету и повторите попытку.' };
  if (error.kind === 'timeout') return { title: 'Сервер отвечает слишком долго', hint: 'Сеть медленная или сервер перегружен. Повторите попытку.' };
  if (error.kind === 'parse') return { title: 'Некорректный ответ сервера', hint: 'Сервер вернул данные в неожиданном формате.' };
  if (error.status === 404) return { title: 'Не найдено (404)', hint: 'Такой страницы или книги не существует.' };
  if (error.status === 429) return { title: 'Слишком много запросов (429)', hint: 'Подождите немного и повторите.' };
  if (error.status >= 500) return { title: `Ошибка на стороне сервера (${error.status})`, hint: 'Это не ваша вина — попробуйте позже.' };
  if (error.status >= 400) return { title: `Запрос отклонён (${error.status})`, hint: 'Проверьте параметры запроса.' };
  return { title: 'Что-то пошло не так', hint: 'Повторите попытку.' };
}

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);
const text = (value: unknown, max: number): string => (typeof value === 'string' ? value.slice(0, max) : '');

// Приводит произвольные данные из localStorage к безопасному виду
export function sanitizeSaved(raw: unknown): { wishlist: WishItem[]; filters: Filters } {
  const saved = isRecord(raw) ? raw : {};
  const savedFilters = isRecord(saved.filters) ? saved.filters : {};
  const seen = new Set<string>();
  const wishlist: WishItem[] = [];
  for (const item of Array.isArray(saved.wishlist) ? (saved.wishlist as unknown[]) : []) {
    if (!isRecord(item) || typeof item.id !== 'string' || !/^OL\d+W$/.test(item.id) || seen.has(item.id)) continue;
    seen.add(item.id);
    wishlist.push({
      id: item.id,
      title: text(item.title, 300) || item.id,
      author: text(item.author, 300),
      year: typeof item.year === 'number' && Number.isInteger(item.year) ? item.year : null,
    });
  }
  const genre = GENRES.find((option) => option.id === savedFilters.genre)?.id ?? '';
  const sort = SORTS.find((option) => option.id === savedFilters.sort)?.id ?? '';
  return {
    wishlist,
    filters: { query: text(savedFilters.query, 100), genre, onlyFulltext: savedFilters.onlyFulltext === true, sort },
  };
}
