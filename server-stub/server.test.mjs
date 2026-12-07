import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { createStub } from './server.mjs';

let server; let base;
before(async () => { server = createStub(); await new Promise((r) => server.listen(0, r)); base = `http://localhost:${server.address().port}/api/v1/books`; });
after(() => server.close());

const valid = { title: 'Дюна', author: 'Фрэнк Герберт', isbn: '9780306406157', year: 1965, genre: 'science_fiction', pages: 612, copiesTotal: 3, copiesAvailable: 2, description: '' };
const post = (body, url = base, method = 'POST') => fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

test('POST: 201, 422 по полям, 409 при дубле ISBN, 500 по требованию', async () => {
  // ISBN 9780306406157 уже занят seed-записью → 409
  let r = await post(valid); assert.equal(r.status, 409);
  assert.match((await r.json()).detail, /ISBN/);
  r = await post({ ...valid, isbn: '9783161484100' }); assert.equal(r.status, 201);
  const created = await r.json(); assert.ok(created.id >= 2);
  r = await post({ ...valid, isbn: '9780306406158', year: 3000 }); assert.equal(r.status, 422);
  const fields = (await r.json()).detail.map((e) => e.loc[1]).sort();
  assert.deepEqual(fields, ['isbn', 'year']);
  r = await post({ ...valid, title: 'Ошибка сервера' }); assert.equal(r.status, 500);
});

test('GET: 200 и 404; PUT обновляет', async () => {
  assert.equal((await fetch(`${base}/1`)).status, 200);
  assert.equal((await fetch(`${base}/999`)).status, 404);
  const r = await post({ ...valid, isbn: '9780306406157', title: 'Новое имя' }, `${base}/1`, 'PUT');
  assert.equal(r.status, 200); assert.equal((await r.json()).title, 'Новое имя');
});
