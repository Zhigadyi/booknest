import { test } from 'node:test';
import assert from 'node:assert/strict';
import { sanitizeWishlist, toggleWish } from './model';

const book = { id: 'OL1W', title: 'Дюна', author: 'Ф. Герберт', year: 1965, rating: 4 };

test('toggleWish: добавляет снимок, удаляет по id, не мутирует', () => {
  const empty = Object.freeze([]);
  const added = toggleWish(empty, book);
  assert.deepEqual(added, [{ id: 'OL1W', title: 'Дюна', author: 'Ф. Герберт', year: 1965 }]);
  assert.deepEqual(toggleWish(Object.freeze(added), book), []);
  assert.deepEqual([...empty], []);
});

test('sanitizeWishlist: мусор отбрасывается, дубликаты схлопываются, id собственного API допустимы', () => {
  const r = sanitizeWishlist([{ id: 'OL1W', title: 5 }, { id: 'bad' }, { id: 'OL1W' }, { id: '12', title: 'Своя' }, 7, null]);
  assert.deepEqual(r.map((i) => i.id), ['OL1W', '12']);
  assert.equal(r[0]?.title, 'OL1W');
  for (const junk of [null, undefined, 42, 'x', {}]) assert.deepEqual(sanitizeWishlist(junk), []);
});
