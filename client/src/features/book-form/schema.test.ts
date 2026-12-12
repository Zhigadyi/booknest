import { test } from 'node:test';
import assert from 'node:assert/strict';
import { bookSchema, toDraft } from './schema';

const valid = {
  title: 'Дюна', authorId: 1, isbn: '978-0-306-40615-7', year: 1965, genre: 'science_fiction',
  pages: 612, copiesTotal: 3, description: '',
};
const issues = (value: unknown) => {
  const r = bookSchema.safeParse(value);
  return r.success ? {} : Object.fromEntries(r.error.issues.map((i) => [i.path.join('.'), i.message]));
};

test('корректные данные проходят; ISBN нормализуется', () => {
  const r = bookSchema.safeParse(valid);
  assert.equal(r.success, true);
  assert.equal(toDraft(valid as never).isbn, '9780306406157');
});

test('каждое правило даёт сообщение на своём поле', () => {
  assert.equal(issues({ ...valid, title: '   ' }).title, 'Введите название');
  assert.equal(issues({ ...valid, authorId: 0 }).authorId, 'Выберите автора');
  assert.equal(issues({ ...valid, authorId: Number.NaN }).authorId, 'Выберите автора');
  assert.match(issues({ ...valid, isbn: '123' }).isbn ?? '', /13 цифр/);
  assert.match(issues({ ...valid, year: 1200 }).year ?? '', /1450/);
  assert.match(issues({ ...valid, year: 1965.5 }).year ?? '', /целое/);
  assert.equal(issues({ ...valid, genre: '' }).genre, 'Выберите жанр');
  assert.match(issues({ ...valid, pages: 0 }).pages ?? '', /Минимум 1/);
  assert.match(issues({ ...valid, copiesTotal: 0 }).copiesTotal ?? '', /Минимум 1/);
  assert.match(issues({ ...valid, description: 'я'.repeat(2001) }).description ?? '', /2000/);
});

test('пустое число (NaN из пустого input) — понятная ошибка, а не «Expected number»', () => {
  assert.equal(issues({ ...valid, year: Number.NaN }).year, 'Введите число');
  assert.equal(issues({ ...valid, pages: undefined }).pages, 'Введите число');
});

test('copiesAvailable в форме не передаётся: его считает сервер', () => {
  const r = bookSchema.safeParse({ ...valid, copiesAvailable: 99 });
  assert.equal(r.success && 'copiesAvailable' in r.data, false);
});
