import { coverUrl } from '../api/books.js';
import { errorMessage, hasActiveFilters, isValidQuery, isWished, totalPages, viewStatus } from '../lib/books.js';
import { button, cover, el, panel } from './dom.js';

function bookCard(book, wished) {
  const card = el('article', 'card');
  card.dataset.id = book.id;
  card.append(cover(coverUrl(book.cover), book.title, 'card__cover'));

  const title = el('h3', 'card__title');
  const link = el('a', '', book.title);
  link.href = `book.html?id=${encodeURIComponent(book.id)}`;
  title.append(link);

  const meta = [book.author, book.year].filter(Boolean).join(', ');
  const extra = [book.rating ? `★ ${book.rating.toFixed(1)}` : '', book.fulltext ? 'Полный текст' : ''].filter(Boolean).join(' · ');
  const toggle = button(wished ? 'В списке' : 'Хочу прочитать', 'toggle-wish', 'button button--secondary');
  toggle.setAttribute('aria-pressed', String(wished));
  toggle.setAttribute('aria-label', `${wished ? 'Убрать из списка' : 'Добавить в список'}: ${book.title}`);

  card.append(title, el('p', 'card__meta', meta), ...(extra ? [el('p', 'card__meta', extra)] : []), toggle);
  return card;
}

function pager(state) {
  const pages = totalPages(state.total);
  const nav = el('nav', 'pager');
  nav.setAttribute('aria-label', 'Страницы результатов');
  const prev = button('← Назад', 'prev', 'button button--secondary');
  prev.disabled = state.page <= 1;
  const next = button('Вперёд →', 'next', 'button button--secondary');
  next.disabled = state.page >= pages;
  nav.append(prev, el('span', 'pager__info', `Страница ${state.page} из ${pages}`), next);
  return nav;
}

function wishItem(book) {
  const item = el('li', 'wishlist__item');
  item.dataset.id = book.id;
  const link = el('a', 'wishlist__text', [book.title, book.author].filter(Boolean).join(' — '));
  link.href = `book.html?id=${encodeURIComponent(book.id)}`;
  const remove = button('Удалить', 'remove-wish', 'button button--secondary');
  remove.setAttribute('aria-label', `Удалить из списка: ${book.title}`);
  item.append(link, remove);
  return item;
}

// Ровно один блок на экране: загрузка | успех | пусто | ошибка
function resultsView(state, status) {
  if (status === 'loading') return [panel('status', 'Загрузка…', 'Ищем книги в Open Library')];
  if (status === 'error') {
    const { title, hint } = errorMessage(state.error);
    const box = panel('alert', title, hint);
    box.append(button('Повторить', 'retry'));
    return [box];
  }
  if (status === 'success') {
    const wished = (id) => isWished(state.wishlist, id);
    const grid = el('div', 'grid');
    grid.append(...state.books.map((book) => bookCard(book, wished(book.id))));
    return [grid, pager(state)];
  }
  if (!isValidQuery(state.query)) return [panel('status', 'Начните поиск', 'Введите название или автора — минимум 2 символа.')];
  const box = panel('status', 'Ничего не найдено', 'Попробуйте другой запрос, другой жанр или снимите «только с полным текстом».');
  if (hasActiveFilters(state)) box.append(button('Сбросить фильтры', 'reset'));
  return [box];
}

// Единственная функция, которая меняет DOM страницы каталога: интерфейс = f(state)
export function render(state, refs) {
  const status = viewStatus(state);

  if (refs.query.value !== state.query) refs.query.value = state.query;
  refs.genre.value = state.genre;
  refs.onlyAvailable.checked = state.onlyAvailable;
  refs.sort.value = state.sort;
  refs.reset.disabled = !hasActiveFilters(state);

  refs.results.dataset.status = status;
  refs.results.setAttribute('aria-busy', String(status === 'loading'));
  refs.results.replaceChildren(...resultsView(state, status));
  refs.count.textContent = status === 'success' ? `Найдено книг: ${state.total}` : '';

  refs.wishCount.textContent = String(state.wishlist.length);
  refs.wishEmpty.hidden = state.wishlist.length > 0;
  refs.wishList.hidden = state.wishlist.length === 0;
  refs.wishList.replaceChildren(...state.wishlist.map(wishItem));
}
