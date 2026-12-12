// Единственное место, где вызывается fetch.
import { LIBRARY_API, TIMEOUT_MS } from '../shared/config';
import { ApiError, isAbortError } from '../shared/lib/errors';
import { session } from '../shared/lib/session';

type Params = Record<string, string | number | undefined>;

// Заголовки для всех запросов. Authorization добавляется только здесь (перехватчик ниже) и только для собственного API
const DEFAULT_HEADERS: Record<string, string> = { Accept: 'application/json' };

export function buildUrl(path: string, params: Params = {}, base: string = LIBRARY_API): URL {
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
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  json?: unknown; // тело запроса; сериализуется здесь
  form?: Record<string, string>; // application/x-www-form-urlencoded (вход по OAuth2 password flow)
  auth?: boolean; // false — не добавлять токен и не пытаться обновлять его (сам вход, регистрация, обновление)
}

// Собственным считается только адрес по умолчанию; чужой (другой base) токен не получает
const isOwnApi = (base: string | undefined): boolean => (base ?? LIBRARY_API) === LIBRARY_API;

let refreshing: Promise<boolean> | null = null;

// Обновление access по refresh-токену; параллельные запросы ждут один общий вызов
function refreshAccess(): Promise<boolean> {
  refreshing ??= (async () => {
    const tokens = session.get();
    if (!tokens) return false;
    try {
      const data = (await request('/auth/refresh', { method: 'POST', json: { refresh_token: tokens.refresh }, auth: false })) as {
        access_token?: unknown;
      };
      if (typeof data.access_token !== 'string') return false;
      session.setAccess(data.access_token);
      return true;
    } catch {
      return false;
    }
  })().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

export async function request(path: string, options: RequestOptions = {}): Promise<unknown> {
  try {
    return await send(path, options);
  } catch (error) {
    const own = isOwnApi(options.base) && options.auth !== false;
    if (!(error instanceof ApiError) || error.status !== 401 || !own || !session.get()) throw error;
    // access просрочен или отозван: один раз пробуем обновить и повторить запрос; не вышло — сессия закончена
    if (await refreshAccess()) {
      try {
        return await send(path, options);
      } catch (retryError) {
        if (!(retryError instanceof ApiError) || retryError.status !== 401) throw retryError;
      }
    }
    session.notifyUnauthorized();
    throw error;
  }
}

async function send(
  path: string,
  { params, signal, timeout = TIMEOUT_MS, base, method = 'GET', json, form, auth = true }: RequestOptions,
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

  const headers: Record<string, string> = { ...DEFAULT_HEADERS };
  if (json !== undefined) headers['Content-Type'] = 'application/json';
  if (form !== undefined) headers['Content-Type'] = 'application/x-www-form-urlencoded';
  const tokens = auth && isOwnApi(base) ? session.get() : null;
  if (tokens) headers.Authorization = `Bearer ${tokens.access}`;
  try {
    const response = await fetch(buildUrl(path, params, base), {
      method,
      headers,
      signal: inner.signal,
      body: form !== undefined ? new URLSearchParams(form).toString() : json === undefined ? undefined : JSON.stringify(json),
    });
    // fetch не бросает исключение на 404/500 — проверяем сами; тело ошибки сохраняем для 422/409
    if (!response.ok) {
      const body = (await response.json().catch(() => undefined)) as unknown;
      const requestId = response.headers.get('X-Request-ID');
      // номер запроса из заголовка подставляем, если тело не в едином формате (ответ прокси, чужая ошибка)
      const known = typeof body === 'object' && body !== null && 'request_id' in body;
      throw new ApiError(`HTTP ${response.status}`, 'http', response.status, known || !requestId ? body : { ...(body as object), request_id: requestId });
    }
    if (response.status === 204) return undefined; // DELETE без тела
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
