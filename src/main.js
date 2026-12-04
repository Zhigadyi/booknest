import { isAbortError } from './api/client.js';
import { searchBooks } from './api/books.js';
import { DEBOUNCE_MS, GENRES, SORTS } from './config.js';
import { DEFAULT_FILTERS, isValidQuery, sanitizeSaved, toggleWish, totalPages } from './lib/books.js';
import { debounce } from './lib/debounce.js';
import { loadSaved, save } from './storage.js';
import { render } from './ui/render.js';

const $ = (selector) => document.querySelector(selector);
const refs = {
  form: $('[data-ref="filters"]'),
  query: $('[data-ref="query"]'),
  genre: $('[data-ref="genre"]'),
  onlyAvailable: $('[data-ref="only-available"]'),
  sort: $('[data-ref="sort"]'),
  reset: $('[data-ref="reset"]'),
  count: $('[data-ref="count"]'),
  results: $('[data-ref="results"]'),
  wishCount: $('[data-ref="wish-count"]'),
  wishList: $('[data-ref="wish-list"]'),
  wishEmpty: $('[data-ref="wish-empty"]'),
};

for (const [select, items, first] of [[refs.genre, GENRES, 'Все жанры'], [refs.sort, SORTS, null]]) {
  if (first) select.append(new Option(first, ''));
  for (const item of items) select.append(new Option(item.label, item.id));
}

// Единственный объект состояния приложения
let state = {
  ...sanitizeSaved(loadSaved(), GENRES, SORTS),
  page: 1,
  books: [],
  total: 0,
  loading: false,
  error: null,
};

function update(changes) {
  state = { ...state, ...changes };
  save(state);
  render(state, refs);
}

// ---- загрузка: один запрос «живой», предыдущий отменяется ----
let controller = null;

async function load() {
  controller?.abort();
  if (!isValidQuery(state.query)) {
    controller = null;
    update({ books: [], total: 0, error: null, loading: false });
    return;
  }
  const mine = new AbortController();
  controller = mine;
  update({ loading: true, error: null });
  try {
    const { items, total } = await searchBooks(state, { signal: mine.signal });
    if (controller === mine) update({ books: items, total });
  } catch (error) {
    if (isAbortError(error) || controller !== mine) return; // отмена — не ошибка интерфейса
    update({ books: [], total: 0, error });
  } finally {
    if (controller === mine) update({ loading: false });
  }
}

const debouncedLoad = debounce(load, DEBOUNCE_MS);

function readFilters() {
  return {
    query: refs.query.value,
    genre: refs.genre.value,
    onlyAvailable: refs.onlyAvailable.checked,
    sort: refs.sort.value,
    page: 1,
  };
}

refs.form.addEventListener('input', (event) => {
  if (event.target === refs.query) {
    update(readFilters());
    if (isValidQuery(state.query)) debouncedLoad();
    else {
      debouncedLoad.cancel();
      load(); // слишком короткий запрос: отменяем текущий и очищаем результаты
    }
  }
});
refs.form.addEventListener('change', (event) => {
  if (event.target === refs.query) return;
  debouncedLoad.cancel();
  update(readFilters());
  load();
});
refs.form.addEventListener('submit', (event) => {
  event.preventDefault();
  debouncedLoad.cancel();
  load();
});

function resetFilters() {
  debouncedLoad.cancel();
  update({ ...DEFAULT_FILTERS, page: 1 });
  load();
}

function goToPage(page) {
  update({ page });
  load();
  refs.results.scrollIntoView({ block: 'start' });
}

// Делегирование: один слушатель на контейнер
function onAction(event) {
  const target = event.target.closest('[data-action]');
  if (!target) return;
  const { action } = target.dataset;
  if (action === 'reset') resetFilters();
  else if (action === 'retry') load();
  else if (action === 'prev') goToPage(Math.max(1, state.page - 1));
  else if (action === 'next') goToPage(Math.min(totalPages(state.total), state.page + 1));
  else if (action === 'toggle-wish' || action === 'remove-wish') {
    const id = target.closest('[data-id]')?.dataset.id;
    const book = state.books.find((item) => item.id === id) ?? state.wishlist.find((item) => item.id === id);
    if (book) update({ wishlist: toggleWish(state.wishlist, book) });
  }
}
refs.results.addEventListener('click', onAction);
refs.wishList.addEventListener('click', onAction);
refs.form.addEventListener('click', onAction);

render(state, refs);
if (isValidQuery(state.query)) load();
