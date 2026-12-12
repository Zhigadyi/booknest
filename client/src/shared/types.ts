// Типы предметной области. Перечислимые значения — union-типы, а не string.
export type GenreId = '' | 'fiction' | 'science_fiction' | 'detective' | 'poetry' | 'science';
export type SortId = '' | 'title' | 'year' | '-year';
export type ErrorKind = 'network' | 'timeout' | 'http' | 'parse';
export type ViewStatus = 'loading' | 'success' | 'empty' | 'error';

// Книга в списке. id — строка: он идёт в адрес страницы; число появляется только на границе с API
export interface Book {
  id: string;
  title: string;
  author: string;
  year: number | null;
  genre: string;
  copiesAvailable: number;
  copiesTotal: number;
}

// В списке желаемого хранится снимок книги (локальные данные, на сервер не отправляются)
export type WishItem = Pick<Book, 'id' | 'title' | 'author' | 'year'>;

export interface Author {
  id: number;
  name: string;
}

// То, что пользователь вводит в форму и отправляет API. copiesAvailable здесь нет: его вычисляет сервер
export interface BookDraft {
  title: string;
  authorId: number;
  isbn: string;
  year: number;
  genre: Exclude<GenreId, ''>;
  pages: number;
  copiesTotal: number;
  description: string;
}

export interface BookView {
  id: string;
  title: string;
  description: string;
  author: string;
  copiesAvailable: number;
  copiesTotal: number;
  facts: { label: string; value: string }[];
  draft: Partial<BookDraft>; // для предзаполнения формы редактирования
}

export interface Filters {
  query: string;
  genre: GenreId;
  availableOnly: boolean;
  sort: SortId;
}

export interface SearchParams extends Filters {
  page: number;
}

export interface SearchResult {
  books: Book[];
  total: number;
}

export type LoanStatus = 'active' | 'overdue' | 'returned';
export interface Loan {
  id: number;
  bookId: number;
  bookTitle: string;
  userId: number;
  loanedAt: string;
  dueAt: string;
  returnedAt: string | null;
  status: LoanStatus;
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
