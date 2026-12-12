import type { ErrorKind, ErrorText } from '../types';

export class ApiError extends Error {
  readonly status: number;
  readonly kind: ErrorKind;
  readonly body: unknown; // разобранное тело ответа сервера (для 422/409), если оно было

  constructor(message: string, kind: ErrorKind, status = 0, body?: unknown) {
    super(message);
    this.name = 'ApiError';
    this.kind = kind;
    this.status = status;
    this.body = body;
  }
}

export const isAbortError = (error: unknown): boolean => error instanceof Error && error.name === 'AbortError';

// Тексты для разных видов сбоя: сеть, таймаут, 404, 4xx, 5xx, прочее
export function errorText(error: ApiError): ErrorText {
  if (error.kind === 'network') return { title: 'Нет соединения', hint: 'Проверьте подключение к интернету и повторите попытку.' };
  if (error.kind === 'timeout') return { title: 'Сервер отвечает слишком долго', hint: 'Сеть медленная или сервер перегружен. Повторите попытку.' };
  if (error.kind === 'parse') return { title: 'Некорректный ответ сервера', hint: 'Сервер вернул данные в неожиданном формате.' };
  if (error.status === 401) return { title: 'Нужно войти (401)', hint: 'Сессия закончилась или данные для входа неверны.' };
  if (error.status === 403) return { title: 'Недостаточно прав (403)', hint: 'Эта операция доступна только библиотекарю.' };
  if (error.status === 404) return { title: 'Не найдено (404)', hint: 'Такой страницы или книги не существует.' };
  if (error.status === 409) return { title: 'Конфликт данных (409)', hint: 'Такая запись уже существует.' };
  if (error.status === 422) return { title: 'Данные не прошли проверку (422)', hint: 'Исправьте отмеченные поля.' };
  if (error.status === 429) return { title: 'Слишком много запросов (429)', hint: 'Подождите немного и повторите.' };
  if (error.status >= 500) return { title: `Ошибка на стороне сервера (${error.status})`, hint: 'Это не ваша вина — попробуйте позже.' };
  if (error.status >= 400) return { title: `Запрос отклонён (${error.status})`, hint: 'Проверьте параметры запроса.' };
  return { title: 'Что-то пошло не так', hint: 'Повторите попытку.' };
}
