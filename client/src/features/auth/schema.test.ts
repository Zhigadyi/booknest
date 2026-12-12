import assert from 'node:assert/strict';
import { test } from 'node:test';
import { loginSchema, registerSchema } from './schema.ts';

const good = { email: 'a@b.co', fullName: 'Иван Петров', password: 'Книга2026' };
const messages = (result: { success: boolean; error?: { issues: { message: string }[] } }) => result.error?.issues.map((i) => i.message) ?? [];

test('валидная регистрация проходит', () => {
  assert.equal(registerSchema.safeParse(good).success, true);
});

test('слабые пароли отклоняются', () => {
  for (const password of ['short1', 'только буквы', '12345678', 'Aa1' + 'я'.repeat(40)]) {
    assert.equal(registerSchema.safeParse({ ...good, password }).success, false, password);
  }
});

test('сообщение о составе пароля', () => {
  assert.ok(messages(registerSchema.safeParse({ ...good, password: 'abcdefgh' })).includes('Пароль должен содержать буквы и цифры'));
});

test('e-mail и имя проверяются', () => {
  assert.equal(registerSchema.safeParse({ ...good, email: 'nope' }).success, false);
  assert.equal(registerSchema.safeParse({ ...good, fullName: ' ' }).success, false);
});

test('вход: пароль обязателен, но его сложность не проверяется (иначе подсказка о правилах для чужого аккаунта)', () => {
  assert.equal(loginSchema.safeParse({ email: 'a@b.co', password: 'x' }).success, true);
  assert.equal(loginSchema.safeParse({ email: 'a@b.co', password: '' }).success, false);
});
