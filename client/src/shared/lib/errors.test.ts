import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ApiError, errorText } from './errors';

const body = { code: 'conflict', message: 'Свободных экземпляров нет', details: [], request_id: 'abc12345' };

test('сообщение сервера и номер запроса попадают в текст ошибки', () => {
  const error = new ApiError('HTTP 409', 'http', 409, body);
  assert.equal(error.serverMessage, 'Свободных экземпляров нет');
  assert.equal(error.requestId, 'abc12345');
  const text = errorText(error);
  assert.match(text.hint, /Свободных экземпляров нет/);
  assert.match(text.hint, /abc12345/);
});

test('без тела в едином формате — общая подсказка; 5xx не показывает чужой текст', () => {
  assert.equal(new ApiError('x', 'http', 404).serverMessage, null);
  assert.match(errorText(new ApiError('x', 'http', 404)).hint, /не существует/);
  const server = errorText(new ApiError('x', 'http', 500, { ...body, message: 'внутренняя деталь' }));
  assert.doesNotMatch(server.hint, /внутренняя деталь/);
});
