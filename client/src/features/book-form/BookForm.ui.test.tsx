// Форма книги: проверяем то, что видит и делает пользователь — подписи, сообщения, результат отправки.
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { ApiError } from '../../shared/lib/errors';
import { BookForm } from './BookForm';

const authors = [{ id: 7, name: 'Фрэнк Герберт' }];

test('пустая форма: сообщения у полей, запрос не уходит', async () => {
  const onSubmit = vi.fn();
  render(<BookForm mode="create" authors={authors} defaultValues={{}} onSubmit={onSubmit} />);

  await userEvent.click(screen.getByRole('button', { name: 'Создать книгу' }));

  expect(await screen.findByText('Введите название')).toBeInTheDocument();
  expect(screen.getByLabelText('Название')).toHaveAttribute('aria-invalid', 'true');
  expect(onSubmit).not.toHaveBeenCalled();
});

test('409 сервера показывается у поля ISBN сообщением сервера', async () => {
  const conflict = new ApiError('HTTP 409', 'http', 409, { code: 'conflict', message: 'Книга с таким ISBN уже есть', details: [], request_id: 'r1' });
  const onSubmit = vi.fn().mockRejectedValue(conflict);
  render(
    <BookForm
      mode="create"
      authors={authors}
      defaultValues={{ title: 'Дюна', authorId: 7, isbn: '978-0-306-40615-7', year: 1965, genre: 'science_fiction', pages: 612, copiesTotal: 3, description: '' }}
      onSubmit={onSubmit}
    />,
  );

  await userEvent.click(screen.getByRole('button', { name: 'Создать книгу' }));

  await waitFor(() => expect(onSubmit).toHaveBeenCalled());
  expect(await screen.findByText('Книга с таким ISBN уже есть')).toBeInTheDocument();
  expect(screen.getByLabelText('ISBN-13')).toHaveAttribute('aria-invalid', 'true');
});
