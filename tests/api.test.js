import { test, afterEach } from 'node:test';
import assert from 'node:assert/strict';
import { ApiError, buildUrl, isAbortError, request } from '../src/api/client.js';
import { buildSearchParams, getBookDetails, searchBooks } from '../src/api/books.js';

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

const json = (body, status = 200) => new Response(JSON.stringify(body), { status });
const filters = { query: 'dune', genre: '', onlyAvailable: false, sort: '', page: 1 };

test('buildUrl: базовый URL в одном месте, query через URLSearchParams, пустые значения отбрасываются', () => {
  const url = buildUrl('/search.json', { q: 'war & peace', page: 2, sort: '', x: undefined });
  assert.equal(url.origin, 'https://openlibrary.org');
  assert.equal(url.search, '?q=war+%26+peace&page=2');
});

test('request: код 404 и 500 превращается в ApiError со status', async () => {
  for (const status of [404, 500]) {
    globalThis.fetch = async () => json({}, status);
    await assert.rejects(request('/x'), (e) => e instanceof ApiError && e.status === status && e.kind === 'http');
  }
});

test('request: сетевой сбой → kind=network, битый JSON → kind=parse', async () => {
  globalThis.fetch = async () => { throw new TypeError('Failed to fetch'); };
  await assert.rejects(request('/x'), (e) => e.kind === 'network');
  globalThis.fetch = async () => new Response('<html>', { status: 200 });
  await assert.rejects(request('/x'), (e) => e.kind === 'parse');
});

test('request: отмена снаружи → AbortError (не ApiError), таймаут → kind=timeout', async () => {
  globalThis.fetch = (_url, { signal }) => new Promise((_, reject) => signal.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError'))));
  const controller = new AbortController();
  const pending = request('/x', { signal: controller.signal });
  controller.abort();
  await assert.rejects(pending, (e) => isAbortError(e) && !(e instanceof ApiError));
  await assert.rejects(request('/x', { timeout: 20 }), (e) => e.kind === 'timeout');
});

test('searchBooks: маппинг ответа, пропуск записей без ключа, короткий запрос без сети', async () => {
  let calls = 0;
  globalThis.fetch = async (url) => {
    calls += 1;
    assert.match(String(url), /limit=20/);
    return json({ numFound: 45, docs: [{ key: '/works/OL1W', title: 'Dune', author_name: ['F. Herbert'], first_publish_year: 1965, cover_i: 7, ratings_average: 4.2, has_fulltext: true }, { title: 'без ключа' }] });
  };
  const result = await searchBooks(filters);
  assert.equal(result.total, 45);
  assert.deepEqual(result.items, [{ id: 'OL1W', title: 'Dune', author: 'F. Herbert', year: 1965, rating: 4.2, cover: 7, fulltext: true }]);
  assert.deepEqual(await searchBooks({ ...filters, query: 'd' }), { items: [], total: 0 });
  assert.equal(calls, 1);
});

test('buildSearchParams: жанр и «полный текст» уходят в q', () => {
  const p = buildSearchParams({ ...filters, genre: 'poetry', onlyAvailable: true, sort: 'new', page: 3 });
  assert.equal(p.q, 'dune subject:"poetry" has_fulltext:true');
  assert.equal(p.sort, 'new');
  assert.equal(p.page, 3);
});

test('getBookDetails: параллельные запросы, частичный сбой авторов и рейтинга не ломает страницу', async () => {
  globalThis.fetch = async (url) => {
    const path = new URL(url).pathname;
    if (path === '/works/OL1W.json') return json({ title: 'Dune', description: { value: 'Описание' }, authors: [{ author: { key: '/authors/OL1A' } }, { author: { key: '/authors/OL2A' } }], covers: [5], subjects: ['SF'] });
    if (path === '/works/OL1W/ratings.json') return json({}, 500);
    if (path === '/authors/OL1A.json') return json({ name: 'Frank Herbert' });
    return json({}, 404);
  };
  const book = await getBookDetails('OL1W');
  assert.equal(book.description, 'Описание');
  assert.deepEqual(book.authors, ['Frank Herbert']);
  assert.equal(book.rating, null);
  assert.equal(book.cover, 5);
});

test('getBookDetails: 404 и некорректный id → ApiError 404', async () => {
  globalThis.fetch = async () => json({}, 404);
  await assert.rejects(getBookDetails('OL999W'), (e) => e.status === 404);
  await assert.rejects(getBookDetails('../etc'), (e) => e.status === 404);
});
