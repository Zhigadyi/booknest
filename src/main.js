import { BOOKS, GENRES } from './data/books.js';
import { DEFAULT_FILTERS, sanitizeSaved, toggleWish } from './lib/books.js';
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

// Жанры в select берём из данных: список не дублируется в разметке
for (const genre of GENRES) {
  const option = document.createElement('option');
  option.value = genre.id;
  option.textContent = genre.label;
  refs.genre.append(option);
}

// Единственный объект состояния приложения
let state = sanitizeSaved(loadSaved(), BOOKS, GENRES);

function update(changes) {
  state = { ...state, ...changes };
  save(state);
  render(state, refs);
}

// Одно событие на всю форму фильтров
function readFilters() {
  return {
    query: refs.query.value,
    genre: refs.genre.value,
    onlyAvailable: refs.onlyAvailable.checked,
    sort: refs.sort.value,
  };
}
refs.form.addEventListener('input', () => update(readFilters()));
// change у поля поиска приходит при потере фокуса: это уже учтено в input, а лишняя
// перерисовка между mousedown и mouseup «съедала» клик по кнопке сброса
refs.form.addEventListener('change', (event) => {
  if (event.target !== refs.query) update(readFilters());
});
refs.form.addEventListener('submit', (event) => event.preventDefault());

// Делегирование: один слушатель на контейнер, кнопки появляются и исчезают при перерисовке
function onAction(event) {
  const button = event.target.closest('[data-action]');
  if (!button) return;
  const { action } = button.dataset;
  if (action === 'reset') {
    update({ ...DEFAULT_FILTERS });
    return;
  }
  const id = Number(button.closest('[data-id]')?.dataset.id);
  if (action === 'toggle-wish' || action === 'remove-wish') update({ wishlist: toggleWish(state.wishlist, id) });
}
refs.results.addEventListener('click', onAction);
refs.wishList.addEventListener('click', onAction);
refs.form.addEventListener('click', (event) => {
  if (event.target.closest('[data-action="reset"]')) update({ ...DEFAULT_FILTERS });
});

render(state, refs);
