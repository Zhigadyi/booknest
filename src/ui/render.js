import { BOOKS, GENRES } from '../data/books.js';
import { hasActiveFilters, selectBooks, wishedBooks } from '../lib/books.js';

const genreLabel = (id) => GENRES.find((genre) => genre.id === id)?.label ?? id;

// Помощник: создаёт элемент, текст — только через textContent
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function bookCard(book, wished) {
  const card = el('article', 'card');
  card.dataset.id = String(book.id);

  const cover = el('div', `card__cover card__cover--${book.genre}`);
  cover.append(el('span', 'card__cover-title', book.title));
  const title = el('h3', 'card__title', book.title);
  const meta = el('p', 'card__meta', `${book.author}, ${book.year}`);
  const info = el('p', 'card__meta', `${genreLabel(book.genre)} · ★ ${book.rating.toFixed(1)}`);
  const status = el('p', book.available ? 'card__status' : 'card__status card__status--off', book.available ? 'Доступна' : 'Выдана');

  const button = el('button', 'button button--secondary', wished ? 'В списке' : 'Хочу прочитать');
  button.type = 'button';
  button.dataset.action = 'toggle-wish';
  button.setAttribute('aria-pressed', String(wished));
  button.setAttribute('aria-label', `${wished ? 'Убрать из списка' : 'Добавить в список'}: ${book.title}`);

  card.append(cover, title, meta, info, status, button);
  return card;
}

function wishItem(book) {
  const item = el('li', 'wishlist__item');
  item.dataset.id = String(book.id);
  const text = el('span', 'wishlist__text', `${book.title} — ${book.author}`);
  const button = el('button', 'button button--secondary', 'Удалить');
  button.type = 'button';
  button.dataset.action = 'remove-wish';
  button.setAttribute('aria-label', `Удалить из списка: ${book.title}`);
  item.append(text, button);
  return item;
}

function emptyState(state) {
  const box = el('div', 'empty');
  box.append(el('p', 'empty__title', 'Ничего не найдено'));
  box.append(el('p', 'empty__hint', 'Попробуйте изменить запрос, выбрать другой жанр или снять фильтр «только доступные».'));
  if (hasActiveFilters(state)) {
    const reset = el('button', 'button', 'Сбросить фильтры');
    reset.type = 'button';
    reset.dataset.action = 'reset';
    box.append(reset);
  }
  return box;
}

// Единственная функция, которая меняет DOM: интерфейс = f(state)
export function render(state, refs) {
  const wished = new Set(state.wishlist);
  const found = selectBooks(BOOKS, state);

  // поля формы синхронизируем, только если значение отличается (иначе пропадёт каретка)
  if (refs.query.value !== state.query) refs.query.value = state.query;
  refs.genre.value = state.genre;
  refs.onlyAvailable.checked = state.onlyAvailable;
  refs.sort.value = state.sort;
  refs.reset.disabled = !hasActiveFilters(state);

  refs.count.textContent = `Найдено книг: ${found.length} из ${BOOKS.length}`;
  refs.results.replaceChildren(...(found.length ? found.map((book) => bookCard(book, wished.has(book.id))) : [emptyState(state)]));

  const list = wishedBooks(BOOKS, state.wishlist);
  refs.wishCount.textContent = String(list.length);
  refs.wishEmpty.hidden = list.length > 0;
  refs.wishList.hidden = list.length === 0;
  refs.wishList.replaceChildren(...list.map(wishItem));
}
