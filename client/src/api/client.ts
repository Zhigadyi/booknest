// Единственное место, где вызывается fetch.
import { API_BASE, TIMEOUT_MS } from '../shared/config';
import { ApiError, isAbortError } from '../shared/lib/errors';

type Params = Record<string, string | number | undefined>;

// Заголовки для всех запросов — добавляются здесь и больше нигде (например, Authorization в ЛР 9)
const DEFAULT_HEADERS: Record<string, string> = { Accept: 'application/json' };

export function buildUrl(path: string, params: Params = {}, base: string = API_BASE): URL {
  // base может быть относительным (/api/v1) — тогда достраиваем до origin страницы
  const url = new URL(base.replace(/\/+$/, '') + path, window.location.origin);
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
  base?: string;
  method?: 'GET' | 'POST' | 'PUT';
  json?: unknown; // тело запроса; сериализуется здесь
}

export async function request(
  path: string,
  { params, signal, timeout = TIMEOUT_MS, base, method = 'GET', json }: RequestOptions = {},
): Promise<unknown> {
  const inner = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    inner.abort();
  }, timeout);
  const onOuterAbort = () => inner.abort();
  if (signal?.aborted) inner.abort();
  else signal?.addEventListener('abort', onOuterAbort, { once: true });

  const headers = json === undefined ? DEFAULT_HEADERS : { ...DEFAULT_HEADERS, 'Content-Type': 'application/json' };
  try {
    const response = await fetch(buildUrl(path, params, base), {
      method,
      headers,
      signal: inner.signal,
      body: json === undefined ? undefined : JSON.stringify(json),
    });
    // fetch не бросает исключение на 404/500 — проверяем сами; тело ошибки сохраняем для 422/409
    if (!response.ok) {
      const body = (await response.json().catch(() => undefined)) as unknown;
      throw new ApiError(`HTTP ${response.status}`, 'http', response.status, body);
    }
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
