import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createSession } from './session.ts';
import type { StorageLike } from './session.ts';

function memoryStorage(initial: Record<string, string> = {}): StorageLike & { data: Record<string, string> } {
  const data = { ...initial };
  return {
    data,
    getItem: (key) => data[key] ?? null,
    setItem: (key, value) => void (data[key] = value),
    removeItem: (key) => void delete data[key],
  };
}

test('токены сохраняются и читаются', () => {
  const session = createSession(memoryStorage());
  assert.equal(session.get(), null);
  session.set({ access: 'a', refresh: 'r' });
  assert.deepEqual(session.get(), { access: 'a', refresh: 'r' });
});

test('setAccess меняет только access и не создаёт сессию из ничего', () => {
  const session = createSession(memoryStorage());
  session.setAccess('x');
  assert.equal(session.get(), null);
  session.set({ access: 'a', refresh: 'r' });
  session.setAccess('b');
  assert.deepEqual(session.get(), { access: 'b', refresh: 'r' });
});

test('битое или неполное содержимое хранилища — «не вошли»', () => {
  for (const raw of ['{', 'null', '{"access":"a"}', '{"access":"","refresh":"r"}', '[]', '"x"']) {
    assert.equal(createSession(memoryStorage({ 'booknest:tokens': raw })).get(), null, raw);
  }
});

test('notifyUnauthorized стирает токены и зовёт подписчиков; отписка работает', () => {
  const session = createSession(memoryStorage());
  session.set({ access: 'a', refresh: 'r' });
  let calls = 0;
  const off = session.onUnauthorized(() => void calls++);
  session.notifyUnauthorized();
  assert.equal(calls, 1);
  assert.equal(session.get(), null);
  off();
  session.notifyUnauthorized();
  assert.equal(calls, 1);
});

test('хранилище, которое бросает исключения, не ломает сессию (память страницы)', () => {
  const broken: StorageLike = {
    getItem: () => {
      throw new Error('denied');
    },
    setItem: () => {
      throw new Error('denied');
    },
    removeItem: () => {
      throw new Error('denied');
    },
  };
  const session = createSession(broken);
  session.set({ access: 'a', refresh: 'r' });
  assert.doesNotThrow(() => session.get());
  assert.doesNotThrow(() => session.clear());
});

test('в хранилище лежат только токены, без e-mail и имени', () => {
  const storage = memoryStorage();
  createSession(storage).set({ access: 'a', refresh: 'r' });
  assert.deepEqual(Object.keys(JSON.parse(storage.data['booknest:tokens'] ?? '{}')), ['access', 'refresh']);
});
