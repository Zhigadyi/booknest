import { test } from 'node:test';
import assert from 'node:assert/strict';
import { BOOKS, GENRES } from '../src/data/books.js';
import {
  DEFAULT_FILTERS, filterBooks, hasActiveFilters, sanitizeSaved, selectBooks, sortBooks, toggleWish,
} from '../src/lib/books.js';

const sample = [
  { id: 1, title: 'Ёлка', author: 'Иван Петров', year: 2000, genre: 'novel', rating: 4, available: true },
  { id: 2, title: 'Арка', author: 'Пётр Иванов', year: 2020, genre: 'scifi', rating: 5, available: false },
  { id: 3, title: 'Бор', author: 'Анна Лес', year: 2010, genre: 'novel', rating: 5, available: true },
];

test('данные: 40 книг, 5 жанров, уникальные id', () => {
  assert.equal(BOOKS.length, 40);
  assert.equal(GENRES.length, 5);
  assert.equal(new Set(BOOKS.map((b) => b.id)).size, 40);
  for (const book of BOOKS) assert.ok(GENRES.some((g) => g.id === book.genre), book.title);
});

test('поиск: по названию и автору, без учёта регистра и ё/е', () => {
  assert.deepEqual(filterBooks(sample, { ...DEFAULT_FILTERS, query: 'ЕЛКА' }).map((b) => b.id), [1]);
  assert.deepEqual(filterBooks(sample, { ...DEFAULT_FILTERS, query: 'петр' }).map((b) => b.id), [1, 2]);
  assert.deepEqual(filterBooks(sample, { ...DEFAULT_FILTERS, query: '   ' }).length, 3);
});

test('фильтры работают в комбинации', () => {
  const r = selectBooks(sample, { query: '', genre: 'novel', onlyAvailable: true, sort: 'rating' });
  assert.deepEqual(r.map((b) => b.id), [3, 1]);
  assert.deepEqual(selectBooks(sample, { query: 'арка', genre: 'novel', onlyAvailable: false, sort: 'title' }), []);
});

test('сортировка: название, год, рейтинг', () => {
  assert.deepEqual(sortBooks(sample, 'title').map((b) => b.id), [2, 3, 1]);
  assert.deepEqual(sortBooks(sample, 'year').map((b) => b.id), [2, 3, 1]);
  assert.deepEqual(sortBooks(sample, 'rating').map((b) => b.id), [2, 3, 1]);
});

test('функции lib не мутируют аргументы', () => {
  const frozen = Object.freeze(sample.map((b) => Object.freeze({ ...b })));
  const before = JSON.stringify(frozen);
  sortBooks(frozen, 'year');
  selectBooks(frozen, { ...DEFAULT_FILTERS, query: 'а' });
  const wish = Object.freeze([1, 2]);
  assert.deepEqual(toggleWish(wish, 3), [1, 2, 3]);
  assert.deepEqual(toggleWish(wish, 1), [2]);
  assert.equal(JSON.stringify(frozen), before);
  assert.deepEqual([...wish], [1, 2]);
});

test('sanitizeSaved: мусор заменяется значениями по умолчанию', () => {
  const clean = sanitizeSaved({ wishlist: [1, 1, 999, 'x'], query: 5, genre: 'zzz', sort: 'bad', onlyAvailable: 'yes' }, BOOKS, GENRES);
  assert.deepEqual(clean, { wishlist: [1], ...DEFAULT_FILTERS });
  for (const junk of [null, undefined, 42, 'str', [], { wishlist: 'no' }]) {
    assert.deepEqual(sanitizeSaved(junk, BOOKS, GENRES).wishlist, []);
  }
  assert.equal(sanitizeSaved({ genre: 'poetry', sort: 'year' }, BOOKS, GENRES).genre, 'poetry');
});

test('hasActiveFilters', () => {
  assert.equal(hasActiveFilters(DEFAULT_FILTERS), false);
  assert.equal(hasActiveFilters({ ...DEFAULT_FILTERS, sort: 'year' }), true);
});
