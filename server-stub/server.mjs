// Сервер-заглушка контракта BookNest API (/api/v1). Нужен, чтобы проверять 422/409/5xx в форме
// до появления настоящего backend (ЛР 7 реализует тот же контракт на FastAPI). Данные — в памяти.
import { createServer } from 'node:http';

const GENRES = ['fiction', 'science_fiction', 'detective', 'poetry', 'science'];
const books = new Map([[1, { id: 1, title: 'Тестовая книга', author: 'Автор Тестов', isbn: '9780306406157', year: 1999, genre: 'science', pages: 320, copiesTotal: 4, copiesAvailable: 3, description: 'Запись для проверки редактирования.' }]]);
let nextId = 2;

const isbn13Valid = (isbn) => {
  if (!/^\d{13}$/.test(isbn)) return false;
  const sum = [...isbn].slice(0, 12).reduce((acc, d, i) => acc + Number(d) * (i % 2 ? 3 : 1), 0);
  return (10 - (sum % 10)) % 10 === Number(isbn[12]);
};

// Возвращает список ошибок в формате FastAPI: [{ loc: ['body', поле], msg, type }]
function validate(body) {
  const errors = [];
  const bad = (field, msg) => errors.push({ loc: ['body', field], msg, type: 'value_error' });
  if (typeof body.title !== 'string' || !body.title.trim() || body.title.length > 200) bad('title', 'Название: от 1 до 200 символов');
  if (typeof body.author !== 'string' || body.author.trim().length < 2) bad('author', 'Автор: минимум 2 символа');
  if (typeof body.isbn !== 'string' || !isbn13Valid(body.isbn)) bad('isbn', 'Неверный ISBN: не сходится контрольная цифра');
  if (!Number.isInteger(body.year) || body.year < 1450 || body.year > new Date().getFullYear()) bad('year', 'Год вне допустимого диапазона');
  if (!GENRES.includes(body.genre)) bad('genre', 'Неизвестный жанр');
  if (!Number.isInteger(body.pages) || body.pages < 1 || body.pages > 10000) bad('pages', 'Страниц: от 1 до 10000');
  if (!Number.isInteger(body.copiesTotal) || body.copiesTotal < 1) bad('copiesTotal', 'Всего экземпляров: минимум 1');
  if (!Number.isInteger(body.copiesAvailable) || body.copiesAvailable < 0 || body.copiesAvailable > body.copiesTotal) bad('copiesAvailable', 'Доступных: от 0 до общего числа');
  if (typeof body.description !== 'string' || body.description.length > 2000) bad('description', 'Описание: до 2000 символов');
  return errors;
}

const send = (res, status, payload) => {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(payload === undefined ? '' : JSON.stringify(payload));
};

async function readJson(req) {
  let raw = '';
  for await (const chunk of req) raw += chunk;
  try {
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' ? parsed : null;
  } catch {
    return null;
  }
}

export function createStub() {
  return createServer(async (req, res) => {
    const url = new URL(req.url ?? '/', 'http://stub');
    const match = /^\/api\/v1\/books(?:\/(\d+))?$/.exec(url.pathname);
    if (!match) return send(res, 404, { detail: 'Not Found' });
    const id = match[1] ? Number(match[1]) : null;

    if (req.method === 'GET' && id !== null) {
      const book = books.get(id);
      return book ? send(res, 200, book) : send(res, 404, { detail: 'Книга не найдена' });
    }
    if ((req.method === 'POST' && id === null) || (req.method === 'PUT' && id !== null)) {
      const body = await readJson(req);
      if (!body) return send(res, 400, { detail: 'Некорректный JSON' });
      if (body.title === 'Ошибка сервера') return send(res, 500, { detail: 'Internal Server Error' }); // демонстрация общей ошибки
      const errors = validate(body);
      if (errors.length) return send(res, 422, { detail: errors });
      const duplicate = [...books.values()].find((book) => book.isbn === body.isbn && book.id !== id);
      if (duplicate) return send(res, 409, { detail: 'Книга с таким ISBN уже есть в каталоге' });
      if (id !== null && !books.has(id)) return send(res, 404, { detail: 'Книга не найдена' });
      const saved = { ...(id === null ? {} : books.get(id)), ...body, id: id ?? nextId++ };
      books.set(saved.id, saved);
      return send(res, id === null ? 201 : 200, saved);
    }
    return send(res, 405, { detail: 'Method Not Allowed' });
  });
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const port = Number(process.env.PORT ?? 8000);
  createStub().listen(port, () => console.log(`BookNest API stub: http://localhost:${port}/api/v1/books`));
}
