// Поведение формы входа глазами пользователя: элементы ищутся по роли и подписи, а не по классам и разметке.
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { ApiError } from '../../shared/lib/errors';
import { LoginForm } from './AuthForm';

test('пустая отправка показывает ошибки у полей и не вызывает сервер', async () => {
  const onSubmit = vi.fn().mockResolvedValue(undefined);
  render(<LoginForm onSubmit={onSubmit} />);

  await userEvent.click(screen.getByRole('button', { name: 'Войти' }));

  expect(await screen.findAllByRole('alert')).not.toHaveLength(0);
  expect(screen.getByLabelText('E-mail')).toHaveAttribute('aria-invalid', 'true');
  expect(onSubmit).not.toHaveBeenCalled();
});

test('верные данные уходят в onSubmit; ответ 401 показывается как «Неверный e-mail или пароль»', async () => {
  const onSubmit = vi.fn().mockRejectedValue(new ApiError('HTTP 401', 'http', 401, { code: 'unauthorized', message: 'x', details: [], request_id: 'r' }));
  render(<LoginForm onSubmit={onSubmit} />);

  await userEvent.type(screen.getByLabelText('E-mail'), 'member@example.com');
  await userEvent.type(screen.getByLabelText('Пароль'), 'Книга2026');
  await userEvent.click(screen.getByRole('button', { name: 'Войти' }));

  await waitFor(() => expect(onSubmit).toHaveBeenCalledWith({ email: 'member@example.com', password: 'Книга2026' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Неверный e-mail или пароль');
});
