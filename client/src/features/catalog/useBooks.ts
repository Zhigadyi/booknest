import { useCallback } from 'react';
import { searchBooks } from '../../api/books';
import { useFetch } from '../../shared/hooks/useFetch';
import type { ApiError } from '../../shared/lib/errors';
import type { Book, SearchParams } from '../../shared/types';

export interface BooksResult {
  loading: boolean;
  error: ApiError | null;
  books: readonly Book[];
  total: number;
  retry: () => void;
}

const NONE: readonly Book[] = [];

// Список книг с фильтрами поверх useFetch
export function useBooks({ query, genre, availableOnly, sort, page }: SearchParams): BooksResult {
  const fetcher = useCallback(
    (signal: AbortSignal) => searchBooks({ query, genre, availableOnly, sort, page }, signal),
    [query, genre, availableOnly, sort, page],
  );
  const state = useFetch(fetcher);
  return {
    loading: state.loading,
    error: state.error,
    books: state.data?.books ?? NONE,
    total: state.data?.total ?? 0,
    retry: state.retry,
  };
}
