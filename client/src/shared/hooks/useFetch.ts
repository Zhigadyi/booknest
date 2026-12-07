import { useEffect, useState } from 'react';
import { ApiError, isAbortError } from '../lib/errors';

export type Fetcher<T> = (signal: AbortSignal) => Promise<T>;

export interface FetchState<T> {
  loading: boolean;
  error: ApiError | null;
  data: T | null;
  retry: () => void;
}

interface Settled<T> {
  fetcher: Fetcher<T>;
  attempt: number;
  data: T | null;
  error: ApiError | null;
}

// Универсальный хук запроса. Правила:
//  • fetcher должен быть стабилен (useCallback): смена его идентичности = новый запрос;
//  • `null` вместо fetcher — запрос не нужен (состояние «простаивает», loading=false);
//  • loading не хранится флагом, а выводится: «ответ для текущего fetcher/attempt ещё не пришёл»,
//    поэтому индикатор не может зависнуть; устаревшие ответы отбрасываются сами;
//  • cleanup эффекта отменяет запрос через AbortController.
export function useFetch<T>(fetcher: Fetcher<T> | null): FetchState<T> {
  const [attempt, setAttempt] = useState(0);
  const [settled, setSettled] = useState<Settled<T> | null>(null);

  useEffect(() => {
    if (!fetcher) return;
    const controller = new AbortController();
    fetcher(controller.signal)
      .then((data) => setSettled({ fetcher, attempt, data, error: null }))
      .catch((error: unknown) => {
        if (isAbortError(error)) return; // отмена — не ошибка интерфейса
        const apiError = error instanceof ApiError ? error : new ApiError('Неизвестная ошибка', 'network');
        setSettled({ fetcher, attempt, data: null, error: apiError });
      });
    return () => controller.abort();
  }, [fetcher, attempt]);

  const retry = () => setAttempt((value) => value + 1);
  if (!fetcher) return { loading: false, error: null, data: null, retry };
  if (settled?.fetcher !== fetcher || settled.attempt !== attempt) return { loading: true, error: null, data: null, retry };
  return { loading: false, error: settled.error, data: settled.data, retry };
}
