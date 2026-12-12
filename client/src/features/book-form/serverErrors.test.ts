import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ApiError } from '../../shared/lib/errors';
import { mapServerErrors } from './serverErrors';

const http = (status: number, body?: unknown) => new ApiError(`HTTP ${status}`, 'http', status, body);

test('422: сообщения раскладываются по конкретным полям (формат FastAPI)', () => {
  const m = mapServerErrors(http(422, { code: 'validation_error', message: 'Данные не прошли проверку', request_id: 'r1', details: [
    { loc: ['body', 'isbn'], msg: 'Неверная контрольная цифра' },
    { loc: ['body', 'year'], msg: 'Год из будущего' },
    { loc: ['body', 'year'], msg: 'вторая ошибка того же поля игнорируется' },
  ] }));
  assert.deepEqual(m.fields, { isbn: 'Неверная контрольная цифра', year: 'Год из будущего' });
  assert.equal(m.form, null);
});

test('422 с неизвестным полем уходит в общую ошибку формы', () => {
  const m = mapServerErrors(http(422, { details: [{ loc: ['body', 'unknown'], msg: 'странно' }] }));
  assert.deepEqual(m.fields, {});
  assert.equal(m.form, 'странно');
});

test('422 без разбираемого тела → общая ошибка', () => {
  assert.match(mapServerErrors(http(422)).form ?? '', /422/);
});

test('409: ошибка на поле ISBN', () => {
  const m = mapServerErrors(http(409, { code: 'conflict', message: 'Книга с таким ISBN уже есть', details: [], request_id: 'r2' }));
  assert.deepEqual(m.fields, { isbn: 'Книга с таким ISBN уже есть' });
  assert.equal(m.form, null);
});

test('5xx, сеть, таймаут и неизвестное → общая ошибка, поля не затронуты', () => {
  for (const e of [http(500), http(503), new ApiError('x', 'network'), new ApiError('x', 'timeout'), new Error('boom')]) {
    const m = mapServerErrors(e);
    assert.deepEqual(m.fields, {});
    assert.ok(m.form && m.form.length > 5);
  }
});
