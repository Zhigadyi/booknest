// Мини-сервер статики без зависимостей: `npm start` → http://localhost:5173
// (ES-модули не работают при открытии index.html двойным кликом, нужен http).
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = process.argv[2] ? resolve(process.argv[2]) : resolve(fileURLToPath(new URL('..', import.meta.url)));
const startPort = Number(process.env.PORT) || 5173;
const types = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
};

const handler = async (req, res) => {
  try {
    const { pathname } = new URL(req.url, 'http://localhost');
    const relative = pathname === '/' ? 'index.html' : normalize(decodeURIComponent(pathname)).replace(/^[/\\]+/, '');
    const file = join(root, relative);
    if (!file.startsWith(root) || relative.startsWith('node_modules')) throw new Error('forbidden');

    const body = await readFile(file);
    res.writeHead(200, { 'Content-Type': types[extname(file)] ?? 'application/octet-stream' });
    res.end(body);
  } catch {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Not found');
  }
};

// Если порт занят (например, уже запущена копия), берём следующий свободный.
function start(port, attemptsLeft = 20) {
  const server = createServer(handler);
  server.once('error', (error) => {
    if (error.code === 'EADDRINUSE' && attemptsLeft > 0) {
      console.log(`Порт ${port} занят, пробую ${port + 1}…`);
      start(port + 1, attemptsLeft - 1);
    } else {
      throw error;
    }
  });
  server.listen(port, () => console.log(`Полка: http://localhost:${port}  (остановить: Ctrl+C)`));
}

start(startPort);
