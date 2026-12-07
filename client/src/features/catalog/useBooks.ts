import { useCallback } from 'react';
import { searchBooks } from '../api/books';
import type { ApiError } from '../api/client';
import { isValidQuery } from '../lib/books';
import type { Book, SearchParams } from '../types';
import { useFetch } from './useFetch';

export interface BooksResult {
  loading: boolean;
  error: ApiError | null;
  books: readonly Book[];
  total: number;
  retry: () => void;
}

const NONE: readonly Book[] = [];

// Поиск книг поверх useFetch. Слишком короткий запрос запроса не порождает.
export function useBooks({ query, genre, onlyFulltext, sort, page }: SearchParams): BooksResult {
  const valid = isValidQuery(query);
  const fetcher = useCallback(
    (signal: AbortSignal) => searchBooks({ query, genre, onlyFulltext, sort, page }, signal),
    [query, genre, onlyFulltext, sort, page],
  );
  const state = useFetch(valid ? fetcher : null);
  return {
    loading: state.loading,
    error: state.error,
    books: state.data?.books ?? NONE,
    total: state.data?.total ?? 0,
    retry: state.retry,
  };
}
