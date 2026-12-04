// Чистые функции: не мутируют аргументы и ничего не знают о DOM.

export const SORTS = ['title', 'year', 'rating'];

export const DEFAULT_FILTERS = Object.freeze({
  query: '',
  genre: '',
  onlyAvailable: false,
  sort: 'title',
});

const normalize = (text) => String(text).toLowerCase().replaceAll('ё', 'е').trim();

export function filterBooks(books, { query, genre, onlyAvailable }) {
  const needle = normalize(query);
  return books.filter((book) => {
    if (genre && book.genre !== genre) return false;
    if (onlyAvailable && !book.available) return false;
    if (!needle) return true;
    return normalize(book.title).includes(needle) || normalize(book.author).includes(needle);
  });
}

const comparators = {
  title: (a, b) => a.title.localeCompare(b.title, 'ru'),
  year: (a, b) => b.year - a.year || a.title.localeCompare(b.title, 'ru'),
  rating: (a, b) => b.rating - a.rating || a.title.localeCompare(b.title, 'ru'),
};

// [...books] — копия, чтобы sort() не менял исходный массив
export function sortBooks(books, sort) {
  return [...books].sort(comparators[sort] ?? comparators.title);
}

export function selectBooks(books, filters) {
  return sortBooks(filterBooks(books, filters), filters.sort);
}

export function toggleWish(wishlist, id) {
  return wishlist.includes(id) ? wishlist.filter((item) => item !== id) : [...wishlist, id];
}

export function wishedBooks(books, wishlist) {
  return books.filter((book) => wishlist.includes(book.id));
}

export function hasActiveFilters(filters) {
  return (
    filters.query.trim() !== '' ||
    filters.genre !== DEFAULT_FILTERS.genre ||
    filters.onlyAvailable !== DEFAULT_FILTERS.onlyAvailable ||
    filters.sort !== DEFAULT_FILTERS.sort
  );
}

// Приводит произвольные данные из хранилища к безопасному виду
export function sanitizeSaved(raw, books, genres) {
  const saved = raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {};
  const ids = new Set(books.map((book) => book.id));
  const wishlist = Array.isArray(saved.wishlist)
    ? [...new Set(saved.wishlist.filter((id) => ids.has(id)))]
    : [];
  return {
    wishlist,
    query: typeof saved.query === 'string' ? saved.query.slice(0, 100) : DEFAULT_FILTERS.query,
    genre: genres.some((genre) => genre.id === saved.genre) ? saved.genre : DEFAULT_FILTERS.genre,
    onlyAvailable: saved.onlyAvailable === true,
    sort: SORTS.includes(saved.sort) ? saved.sort : DEFAULT_FILTERS.sort,
  };
}
