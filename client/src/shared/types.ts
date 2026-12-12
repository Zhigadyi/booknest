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

// Черновик книги: то, что пользователь вводит в форму и отправляет собственному API
export interface BookDraft {
  title: string;
  author: string;
  isbn: string;
  year: number;
  genre: Exclude<GenreId, ''>;
  pages: number;
  copiesTotal: number;
  copiesAvailable: number;
  description: string;
}

// Единое представление книги для страницы деталей, независимо от источника (Open Library или свой API)
export interface BookView {
  id: string;
  source: 'openlibrary' | 'library';
  title: string;
  description: string;
  authors: string[];
  cover: number | null;
  facts: { label: string; value: string }[];
  tags: string[];
  draft: Partial<BookDraft>; // для предзаполнения формы редактирования
}

export interface Filters {
  query: string;
  genre: GenreId;
  onlyFulltext: boolean;
  sort: SortId;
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

// Пользователь, как его отдаёт /auth/me (без служебных полей)
export type Role = 'member' | 'librarian';
export interface AuthUser {
  id: number;
  email: string;
  fullName: string;
  role: Role;
}
