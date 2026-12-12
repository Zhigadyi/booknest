// Сквозной тест в настоящем браузере: вход библиотекаря → создание книги → книга видна в каталоге.
// Нужны запущенные backend и клиент (см. README), а также пользователь из backend/scripts/create_user.py.
// Параметры — из окружения: E2E_BASE_URL, E2E_LIBRARIAN_EMAIL, E2E_LIBRARIAN_PASSWORD.
import { expect, test } from '@playwright/test';

const email = process.env.E2E_LIBRARIAN_EMAIL ?? '';
const password = process.env.E2E_LIBRARIAN_PASSWORD ?? '';
test.skip(!email || !password, 'задайте E2E_LIBRARIAN_EMAIL и E2E_LIBRARIAN_PASSWORD');

test('вход → создание книги → книга в списке', async ({ page }) => {
  const title = `E2E книга ${Date.now()}`;
  const isbn = `978${String(Date.now()).slice(-9)}`.padEnd(12, '0');
  const check = (10 - ([...isbn].reduce((sum, d, i) => sum + Number(d) * (i % 2 ? 3 : 1), 0) % 10)) % 10;

  await page.goto('/login');
  await page.getByLabel('E-mail').fill(email);
  await page.getByLabel('Пароль').fill(password);
  await page.getByRole('button', { name: 'Войти' }).click();

  await page.getByRole('link', { name: 'Добавить книгу' }).click();
  await page.getByLabel('Название').fill(title);
  await page.getByLabel('Автор').selectOption({ index: 1 });
  await page.getByLabel('ISBN-13').fill(`${isbn}${check}`);
  await page.getByLabel('Год издания').fill('2001');
  await page.getByLabel('Жанр').selectOption('fiction');
  await page.getByLabel('Страниц').fill('100');
  await page.getByLabel('Всего экземпляров').fill('2');
  await page.getByRole('button', { name: 'Создать книгу' }).click();
  await expect(page.getByRole('heading', { name: title })).toBeVisible();

  await page.goto(`/books?q=${encodeURIComponent(title)}`);
  await expect(page.getByRole('link', { name: title })).toBeVisible();
});
