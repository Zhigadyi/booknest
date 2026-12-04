// Чистые функции: не мутируют аргументы и ничего не знают о DOM и сети.
import { MIN_QUERY, PAGE_SIZE } from '../config.js';

export const DEFAULT_FILTERS = Object.freeze({ query: '', genre: '', onlyAvailable: false, sort: '' });

export const isValidQuery = (query) => query.trim().length >= MIN_QUERY;
export const totalPages = (total) => Math.max(1, Math.ceil(total / PAGE_SIZE));

export function hasActiveFilters(filters) {
  return (
    filters.query.trim() !== '' ||
    filters.genre !== DEFAULT_FILTERS.genre ||
    filters.onlyAvailable !== DEFAULT_FILTERS.onlyAvailable ||
    filters.sort !== DEFAULT_FILTERS.sort
  );
}

// Ровно одно из четырёх состояний — вычисляется из данных, а не хранится флагами
export function viewStatus({ loading, error, books, query }) {
  if (loading) return 'loading';
  if (error) return 'error';
  if (isValidQuery(query) && books.length > 0) return 'success';
  return 'empty';
}

export const isWished = (wishlist, id) => wishlist.some((book) => book.id === id);

export function toggleWish(wishlist, book) {
  if (isWished(wishlist, book.id)) return wishlist.filter((item) => item.id !== book.id);
  const { id, title, author, year } = book;
  return [...wishlist, { id, title, author, year }];
}

// Тексты для разных видов сбоя: сеть, таймаут, 4xx, 5xx, прочее
export function errorMessage(error) {
  const status = error?.status ?? 0;
  if (error?.kind === 'network') return { title: 'Нет соединения', hint: 'Проверьте подключение к интернету и повторите попытку.' };
  if (error?.kind === 'timeout') return { title: 'Сервер отвечает слишком долго', hint: 'Сеть медленная или сервер перегружен. Повторите попытку.' };
  if (error?.kind === 'parse') return { title: 'Некорректный ответ сервера', hint: 'Сервер вернул данные в неожиданном формате.' };
  if (status === 404) return { title: 'Не найдено (404)', hint: 'Такой страницы или книги не существует.' };
  if (status === 429) return { title: 'Слишком много запросов (429)', hint: 'Подождите немного и повторите.' };
  if (status >= 400 && status < 500) return { title: `Запрос отклонён (${status})`, hint: 'Проверьте параметры запроса.' };
  if (status >= 500) return { title: `Ошибка на стороне сервера (${status})`, hint: 'Это не ваша вина — попробуйте позже.' };
  return { title: 'Что-то пошло не так', hint: 'Повторите попытку.' };
}

const text = (value, max) => (typeof value === 'string' ? value.slice(0, max) : '');

// Приводит произвольные данные из хранилища к безопасному виду
export function sanitizeSaved(raw, genres, sorts) {
  const saved = raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {};
  const seen = new Set();
  const wishlist = [];
  for (const item of Array.isArray(saved.wishlist) ? saved.wishlist : []) {
    if (!item || typeof item !== 'object' || typeof item.id !== 'string' || !/^OL\d+W$/.test(item.id) || seen.has(item.id)) continue;
    seen.add(item.id);
    wishlist.push({ id: item.id, title: text(item.title, 300) || item.id, author: text(item.author, 300), year: Number.isInteger(item.year) ? item.year : null });
  }
  return {
    wishlist,
    query: text(saved.query, 100),
    genre: genres.some((genre) => genre.id === saved.genre) ? saved.genre : DEFAULT_FILTERS.genre,
    onlyAvailable: saved.onlyAvailable === true,
    sort: sorts.some((sort) => sort.id === saved.sort) ? saved.sort : DEFAULT_FILTERS.sort,
  };
}
