// Чистые функции каталога: не мутируют аргументы, не знают о React, DOM и сети.
import { PAGE_SIZE } from '../../shared/config';
import type { ApiError } from '../../shared/lib/errors';
import type { Book, Filters, ViewStatus } from '../../shared/types';

export const DEFAULT_FILTERS: Filters = { query: '', genre: '', availableOnly: false, sort: '' };

export const totalPages = (total: number): number => Math.max(1, Math.ceil(total / PAGE_SIZE));

export function hasActiveFilters(filters: Filters): boolean {
  return (
    filters.query.trim() !== '' ||
    filters.genre !== DEFAULT_FILTERS.genre ||
    filters.availableOnly !== DEFAULT_FILTERS.availableOnly ||
    filters.sort !== DEFAULT_FILTERS.sort
  );
}

// Ровно одно из четырёх состояний страницы с данными
export function viewStatus(loading: boolean, error: ApiError | null, books: readonly Book[]): ViewStatus {
  if (loading) return 'loading';
  if (error) return 'error';
  return books.length > 0 ? 'success' : 'empty';
}
