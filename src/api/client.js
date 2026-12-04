// Единственное место, где вызывается fetch. Знает про URL, query, ошибки и таймаут.
import { API_BASE, TIMEOUT_MS } from '../config.js';

export class ApiError extends Error {
  /**
   * @param {string} message
   * @param {{status?: number, kind: 'network'|'timeout'|'http'|'parse'}} details
   */
  constructor(message, { status = 0, kind }) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.kind = kind;
  }
}

export const isAbortError = (error) => error?.name === 'AbortError';

export function buildUrl(path, params = {}, base = API_BASE) {
  // base может содержать путь (https://host/api), поэтому склеиваем строкой, а не new URL(path, base)
  const url = new URL(base.replace(/\/+$/, '') + path);
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== '') query.set(key, String(value));
  }
  url.search = query.toString();
  return url;
}

export async function request(path, { params, signal, timeout = TIMEOUT_MS, base } = {}) {
  // свой контроллер: объединяет отмену снаружи и таймаут, но различает их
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
    const response = await fetch(buildUrl(path, params, base), { signal: inner.signal });
    // fetch не бросает исключение на 404/500 — проверяем сами
    if (!response.ok) {
      throw new ApiError(`HTTP ${response.status}`, { status: response.status, kind: 'http' });
    }
    try {
      return await response.json();
    } catch (error) {
      if (isAbortError(error)) throw error;
      throw new ApiError('Некорректный JSON', { status: response.status, kind: 'parse' });
    }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (isAbortError(error)) {
      if (timedOut) throw new ApiError('Таймаут', { kind: 'timeout' });
      throw error; // отмена пользователем — не ошибка интерфейса
    }
    throw new ApiError('Сеть недоступна', { kind: 'network' });
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', onOuterAbort);
  }
}
