import { useEffect, useState } from 'react';
import { searchBooks } from '../api/books';
import { ApiError, isAbortError } from '../api/client';
import { isValidQuery } from '../lib/books';
import type { Book, SearchParams } from '../types';

interface Settled {
  key: string;
  books: Book[];
  total: number;
  error: ApiError | null;
}

export interface BookSearch {
  loading: boolean;
  error: ApiError | null;
  books: readonly Book[];
  total: number;
  retry: () => void;
}

const EMPTY: readonly Book[] = [];

// «Загрузка» не хранится флагом: это ситуация, когда ответ ещё не получен для текущего ключа запроса.
// Поэтому индикатор не может «зависнуть» — он исчезает вместе с устаревшим ключом.
export function useBookSearch({ query, genre, onlyFulltext, sort, page }: SearchParams): BookSearch {
  const [attempt, setAttempt] = useState(0);
  const [settled, setSettled] = useState<Settled | null>(null);
  const valid = isValidQuery(query);
  const key = valid ? JSON.stringify([query, genre, onlyFulltext, sort, page, attempt]) : '';

  useEffect(() => {
    if (!valid) return;
    const controller = new AbortController();
    searchBooks({ query, genre, onlyFulltext, sort, page }, controller.signal)
      .then((result) => setSettled({ key, books: result.books, total: result.total, error: null }))
      .catch((error: unknown) => {
        if (isAbortError(error)) return; // отмена — не ошибка интерфейса
        const apiError = error instanceof ApiError ? error : new ApiError('Неизвестная ошибка', 'network');
        setSettled({ key, books: [], total: 0, error: apiError });
      });
    return () => controller.abort(); // очистка: смена параметров отменяет предыдущий запрос
  }, [valid, key, query, genre, onlyFulltext, sort, page]);

  const retry = () => setAttempt((value) => value + 1);
  if (!valid) return { loading: false, error: null, books: EMPTY, total: 0, retry };
  if (settled?.key !== key) return { loading: true, error: null, books: EMPTY, total: 0, retry };
  return { loading: false, error: settled.error, books: settled.books, total: settled.total, retry };
}
