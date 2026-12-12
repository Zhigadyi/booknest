// Перехватчик в client.ts: токен только на собственный API, один повтор после обновления, выход при провале.
import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

interface Call {
  url: string;
  method: string;
  headers: Record<string, string>;
  body: string | undefined;
}

const calls: Call[] = [];
let handler: (call: Call) => { status: number; body?: unknown; headers?: Record<string, string> };

(globalThis as unknown as { window: unknown }).window = { location: { origin: 'http://localhost:5173', search: '' } };
(globalThis as unknown as { fetch: unknown }).fetch = (url: URL, init: { method: string; headers: Record<string, string>; body?: string }) => {
  const call: Call = { url: url.toString(), method: init.method, headers: init.headers, body: init.body };
  calls.push(call);
  const { status, body, headers } = handler(call);
  return Promise.resolve({ ok: status >= 200 && status < 300, status, headers: new Headers(headers), json: () => (body === undefined ? Promise.reject(new Error('no body')) : Promise.resolve(body)) });
};

const { request } = await import('./client.ts');
const { session } = await import('../shared/lib/session.ts');
const { LIBRARY_API } = await import('../shared/config.ts');

beforeEach(() => {
  calls.length = 0;
  session.clear();
});
afterEach(() => session.clear());

test('токен добавляется к запросам собственного API', async () => {
  session.set({ access: 'ACCESS', refresh: 'REFRESH' });
  handler = () => ({ status: 200, body: {} });
  await request('/books', { base: LIBRARY_API });
  assert.equal(calls[0]?.headers.Authorization, 'Bearer ACCESS');
});

test('токен НЕ уходит на сторонний адрес', async () => {
  session.set({ access: 'ACCESS', refresh: 'REFRESH' });
  handler = () => ({ status: 200, body: {} });
  await request('/search.json', { base: 'https://evil.example' });
  assert.ok(calls.every((call) => call.headers.Authorization === undefined));
});

test('без токена заголовка нет', async () => {
  handler = () => ({ status: 200, body: {} });
  await request('/books', { base: LIBRARY_API });
  assert.equal(calls[0]?.headers.Authorization, undefined);
});

test('401 → обновление access → повтор запроса с новым токеном', async () => {
  session.set({ access: 'OLD', refresh: 'REFRESH' });
  handler = (call) => {
    if (call.url.endsWith('/auth/refresh')) return { status: 200, body: { access_token: 'NEW' } };
    return call.headers.Authorization === 'Bearer NEW' ? { status: 200, body: { ok: true } } : { status: 401, body: { detail: 'x' } };
  };
  assert.deepEqual(await request('/loans', { base: LIBRARY_API }), { ok: true });
  assert.deepEqual(
    calls.map((c) => c.url.replace('http://localhost:5173/api/v1', '')),
    ['/loans', '/auth/refresh', '/loans'],
  );
  assert.equal(JSON.parse(calls[1]?.body ?? '{}').refresh_token, 'REFRESH');
  assert.equal(session.get()?.access, 'NEW');
});

test('одновременные 401 вызывают одно обновление', async () => {
  session.set({ access: 'OLD', refresh: 'R' });
  handler = (call) => {
    if (call.url.endsWith('/auth/refresh')) return { status: 200, body: { access_token: 'NEW' } };
    return call.headers.Authorization === 'Bearer NEW' ? { status: 200, body: {} } : { status: 401 };
  };
  await Promise.all([request('/a', { base: LIBRARY_API }), request('/b', { base: LIBRARY_API }), request('/c', { base: LIBRARY_API })]);
  assert.equal(calls.filter((c) => c.url.endsWith('/auth/refresh')).length, 1);
});

test('обновление не удалось → сессия стёрта, подписчики уведомлены, ошибка 401 доходит до вызывающего', async () => {
  session.set({ access: 'OLD', refresh: 'DEAD' });
  let notified = 0;
  const off = session.onUnauthorized(() => void notified++);
  handler = () => ({ status: 401, body: { detail: 'x' } });
  await assert.rejects(request('/loans', { base: LIBRARY_API }), { status: 401 });
  assert.equal(notified, 1);
  assert.equal(session.get(), null);
  off();
});

test('повтор тоже вернул 401 → выход, без бесконечного цикла', async () => {
  session.set({ access: 'OLD', refresh: 'R' });
  handler = (call) => (call.url.endsWith('/auth/refresh') ? { status: 200, body: { access_token: 'NEW' } } : { status: 401 });
  await assert.rejects(request('/loans', { base: LIBRARY_API }), { status: 401 });
  assert.equal(calls.filter((c) => c.url.endsWith('/auth/refresh')).length, 1);
  assert.equal(session.get(), null);
});

test('401 на вход (auth:false) — обычная ошибка: без обновления и без выхода', async () => {
  session.set({ access: 'OLD', refresh: 'R' });
  let notified = 0;
  const off = session.onUnauthorized(() => void notified++);
  handler = () => ({ status: 401, body: { detail: 'Неверный e-mail или пароль' } });
  await assert.rejects(request('/auth/token', { base: LIBRARY_API, method: 'POST', form: { username: 'a', password: 'b' }, auth: false }), {
    status: 401,
  });
  assert.equal(calls.length, 1);
  assert.equal(notified, 0);
  assert.equal(calls[0]?.headers.Authorization, undefined);
  off();
});

test('форма входа отправляется как application/x-www-form-urlencoded', async () => {
  handler = () => ({ status: 200, body: {} });
  await request('/auth/token', { base: LIBRARY_API, method: 'POST', form: { username: 'a@b.co', password: 'p w' }, auth: false });
  assert.equal(calls[0]?.headers['Content-Type'], 'application/x-www-form-urlencoded');
  assert.equal(calls[0]?.body, 'username=a%40b.co&password=p+w');
});

test('403 не приводит к выходу из системы', async () => {
  session.set({ access: 'A', refresh: 'R' });
  handler = () => ({ status: 403, body: { detail: 'Недостаточно прав' } });
  await assert.rejects(request('/books', { base: LIBRARY_API, method: 'POST', json: {} }), { status: 403 });
  assert.deepEqual(session.get(), { access: 'A', refresh: 'R' });
});

test('номер запроса из заголовка X-Request-ID попадает в ошибку, если тело не в едином формате', async () => {
  handler = () => ({ status: 502, body: undefined, headers: { 'X-Request-ID': 'proxy-req-0001' } });
  await assert.rejects(request('/books'), (error: { requestId?: string | null }) => error.requestId === 'proxy-req-0001');
});
