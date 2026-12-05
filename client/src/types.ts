// Типы предметной области. Перечислимые значения — union-типы, а не string.
export type GenreId = '' | 'fiction' | 'science_fiction' | 'detective' | 'poetry' | 'science';
export type SortId = '' | 'new' | 'rating';
export type ErrorKind = 'network' | 'timeout' | 'http' | 'parse';
export type ViewStatus = 'loading' | 'success' | 'empty' | 'error';

export interface Book {
  id: string;
  title: string;
  author: string;
  year: number | null;
  rating: number | null;
  cover: number | null;
  fulltext: boolean;
}

// В списке желаемого хранится снимок книги: данные приходят из сети, локального каталога нет
export type WishItem = Pick<Book, 'id' | 'title' | 'author' | 'year'>;

export interface Filters {
  query: string;
  genre: GenreId;
  onlyFulltext: boolean;
  sort: SortId;
}

export interface SavedState {
  wishlist: WishItem[];
  filters: Filters;
}

export interface SearchParams extends Filters {
  page: number;
}

export interface SearchResult {
  books: Book[];
  total: number;
}

export interface ErrorText {
  title: string;
  hint: string;
}
