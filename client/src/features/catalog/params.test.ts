import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseParams, toSearchParams } from './params';

test('круговой путь: URL → состояние → URL', () => {
  const url = 'q=dune&genre=poetry&available=1&sort=-year&page=3';
  const params = parseParams(new URLSearchParams(url));
  assert.deepEqual(params, { query: 'dune', genre: 'poetry', availableOnly: true, sort: '-year', page: 3 });
  assert.equal(toSearchParams(params).toString(), url);
});

test('значения по умолчанию в URL не пишутся', () => {
  assert.equal(toSearchParams(parseParams(new URLSearchParams())).toString(), '');
});

test('мусор в URL заменяется значениями по умолчанию', () => {
  const p = parseParams(new URLSearchParams('genre=hack&sort=zzz&page=-4&available=yes&q=' + 'x'.repeat(500)));
  assert.equal(p.genre, '');
  assert.equal(p.sort, '');
  assert.equal(p.page, 1);
  assert.equal(p.availableOnly, false);
  assert.equal(p.query.length, 100);
  assert.equal(parseParams(new URLSearchParams('page=1.5')).page, 1);
  assert.equal(parseParams(new URLSearchParams('page=abc')).page, 1);
});
