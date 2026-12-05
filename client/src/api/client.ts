// Единственное место, где вызывается fetch.
import { API_BASE, TIMEOUT_MS } from '../config';
import type { ErrorKind } from '../types';

export class ApiError extends Error {
  readonly status: number;
  readonly kind: ErrorKind;

  constructor(message: string, kind: ErrorKind, status = 0) {
    super(message);
    this.name = 'ApiError';
    this.kind = kind;
    this.status = status;
  }
}

export const isAbortError = (error: unknown): boolean => error instanceof Error && error.name === 'AbortError';

type Params = Record<string, string | number | undefined>;

// Заголовки для всех запросов — добавляются здесь и больше нигде (например, Authorization в ЛР 9)
const DEFAULT_HEADERS: Record<string, string> = { Accept: 'application/json' };

export function buildUrl(path: string, params: Params = {}, base: string = API_BASE): URL {
  const url = new URL(base.replace(/\/+$/, '') + path);
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== '') query.set(key, String(value));
  }
  url.search = query.toString();
  return url;
}

interface RequestOptions {
  params?: Params;
  signal?: AbortSignal;
  timeout?: number;
}

export async function request(path: string, { params, signal, timeout = TIMEOUT_MS }: RequestOptions = {}): Promise<unknown> {
  const inner = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    inner.abort();
  }, timeout);
  const onOuterAbort = () => inner.abort();
  if (signal?.aborted) inner.abort();
  else signal?.addEventListener('abort', onOuterAbort, { once: true });

  try {
    const response = await fetch(buildUrl(path, params), { signal: inner.signal, headers: DEFAULT_HEADERS });
    // fetch не бросает исключение на 404/500 — проверяем сами
    if (!response.ok) throw new ApiError(`HTTP ${response.status}`, 'http', response.status);
    try {
      return (await response.json()) as unknown;
    } catch (error) {
      if (isAbortError(error)) throw error;
      throw new ApiError('Некорректный JSON', 'parse', response.status);
    }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (isAbortError(error)) {
      if (timedOut) throw new ApiError('Таймаут', 'timeout');
      throw error; // отмена пользователем — не ошибка интерфейса
    }
    throw new ApiError('Сеть недоступна', 'network');
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', onOuterAbort);
  }
}
