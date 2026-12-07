// Чистые функции каталога: не мутируют аргументы, не знают о React, DOM и сети.
import { MIN_QUERY, PAGE_SIZE } from '../../shared/config';
import type { ApiError } from '../../shared/lib/errors';
import type { Book, Filters, ViewStatus } from '../../shared/types';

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
