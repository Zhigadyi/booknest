import { test } from 'node:test';
import assert from 'node:assert/strict';
import { GENRES, SORTS } from '../src/config.js';
import {
  DEFAULT_FILTERS, errorMessage, hasActiveFilters, isValidQuery, sanitizeSaved, toggleWish, totalPages, viewStatus,
} from '../src/lib/books.js';

const book = { id: 'OL1W', title: 'Дюна', author: 'Фрэнк Герберт', year: 1965, extra: 'лишнее' };

test('toggleWish: добавляет снимок книги, удаляет по id, не мутирует', () => {
  const wish = Object.freeze([]);
  const added = toggleWish(wish, book);
  assert.deepEqual(added, [{ id: 'OL1W', title: 'Дюна', author: 'Фрэнк Герберт', year: 1965 }]);
  assert.deepEqual(toggleWish(Object.freeze(added), book), []);
  assert.deepEqual([...wish], []);
});

test('viewStatus: всегда ровно одно из четырёх состояний', () => {
  const base = { loading: false, error: null, books: [], query: 'dune' };
  assert.equal(viewStatus({ ...base, loading: true, error: new Error('x'), books: [1] }), 'loading');
  assert.equal(viewStatus({ ...base, error: new Error('x'), books: [1] }), 'error');
  assert.equal(viewStatus({ ...base, books: [1] }), 'success');
  assert.equal(viewStatus(base), 'empty');
  assert.equal(viewStatus({ ...base, query: 'd', books: [1] }), 'empty');
});

test('errorMessage: разные тексты для сети, таймаута, 404, 4xx, 5xx', () => {
  const titles = [
    { kind: 'network' }, { kind: 'timeout' }, { kind: 'http', status: 404 }, { kind: 'http', status: 400 },
    { kind: 'http', status: 503 }, { kind: 'parse' },
  ].map((e) => errorMessage(e).title);
  assert.equal(new Set(titles).size, titles.length);
});

test('totalPages и isValidQuery', () => {
  assert.equal(totalPages(0), 1);
  assert.equal(totalPages(20), 1);
  assert.equal(totalPages(21), 2);
  assert.equal(isValidQuery(' a '), false);
  assert.equal(isValidQuery('ab'), true);
});

test('sanitizeSaved: мусор заменяется значениями по умолчанию', () => {
  const clean = sanitizeSaved({ wishlist: [{ id: 'OL1W', title: 5 }, { id: 'bad' }, { id: 'OL1W' }, 7, null], query: 5, genre: 'zzz', sort: 'bad', onlyAvailable: 'yes' }, GENRES, SORTS);
  assert.deepEqual(clean, { wishlist: [{ id: 'OL1W', title: 'OL1W', author: '', year: null }], ...DEFAULT_FILTERS });
  for (const junk of [null, undefined, 42, 'str', [], { wishlist: 'no' }]) assert.deepEqual(sanitizeSaved(junk, GENRES, SORTS).wishlist, []);
});

test('hasActiveFilters', () => {
  assert.equal(hasActiveFilters(DEFAULT_FILTERS), false);
  assert.equal(hasActiveFilters({ ...DEFAULT_FILTERS, sort: 'new' }), true);
});
