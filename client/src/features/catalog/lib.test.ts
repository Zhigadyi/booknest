import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ApiError, errorText } from '../../shared/lib/errors';
import { DEFAULT_FILTERS, hasActiveFilters, totalPages, viewStatus } from './lib';

test('viewStatus: всегда ровно одно из четырёх состояний', () => {
  const err = new ApiError('x', 'network');
  assert.equal(viewStatus(true, err, [1] as never), 'loading');
  assert.equal(viewStatus(false, err, [1] as never), 'error');
  assert.equal(viewStatus(false, null, [1] as never), 'success');
  assert.equal(viewStatus(false, null, []), 'empty');
});

test('totalPages, hasActiveFilters', () => {
  assert.deepEqual([totalPages(0), totalPages(12), totalPages(13)], [1, 1, 2]);
  assert.equal(hasActiveFilters(DEFAULT_FILTERS), false);
  assert.equal(hasActiveFilters({ ...DEFAULT_FILTERS, sort: 'title' }), true);
});

test('errorText: разные тексты для сети, таймаута, 404, 409, 422, 4xx, 5xx', () => {
  const list = [new ApiError('', 'network'), new ApiError('', 'timeout'), new ApiError('', 'parse'), ...[404, 409, 422, 429, 400, 503].map((s) => new ApiError('', 'http', s))];
  const titles = list.map((e) => errorText(e).title);
  assert.equal(new Set(titles).size, titles.length);
});
