// Каталог — только собственный API (контракт: backend/app/schemas/book.py). Тела запросов и ответов — camelCase.
import { GENRES, PAGE_SIZE } from '../shared/config';
import { ApiError } from '../shared/lib/errors';
import type { Author, Book, BookDraft, BookView, SearchParams, SearchResult } from '../shared/types';
import { listAuthors } from './authors';
import { request } from './client';

export interface RawBook {
  id: number;
  title: string;
  authorId: number;
  isbn: string;
  year: number;
  genre: string;
  pages: number;
  copiesTotal: number;
  copiesAvailable: number;
  description: string;
}
interface RawPage {
  items: RawBook[];
  total: number;
}

const genreLabel = (id: string): string => GENRES.find((item) => item.id === id)?.label ?? id;
const authorName = (authors: readonly Author[], id: number): string => authors.find((a) => a.id === id)?.name ?? `Автор №${id}`;

export function toBook(raw: RawBook, authors: readonly Author[]): Book {
  return {
    id: String(raw.id),
    title: raw.title,
    author: authorName(authors, raw.authorId),
    year: raw.year,
    genre: genreLabel(raw.genre),
    copiesAvailable: raw.copiesAvailable,
    copiesTotal: raw.copiesTotal,
  };
}

export function toBookView(raw: RawBook, authors: readonly Author[]): BookView {
  return {
    id: String(raw.id),
    title: raw.title,
    description: raw.description,
    author: authorName(authors, raw.authorId),
    copiesAvailable: raw.copiesAvailable,
    copiesTotal: raw.copiesTotal,
    facts: [
      { label: 'Автор', value: authorName(authors, raw.authorId) },
      { label: 'ISBN', value: raw.isbn },
      { label: 'Год издания', value: String(raw.year) },
      { label: 'Жанр', value: genreLabel(raw.genre) },
      { label: 'Страниц', value: String(raw.pages) },
      { label: 'Экземпляры', value: `доступно ${raw.copiesAvailable} из ${raw.copiesTotal}` },
    ],
    draft: {
      title: raw.title,
      authorId: raw.authorId,
      isbn: raw.isbn,
      year: raw.year,
      genre: raw.genre as BookDraft['genre'], // сервер отдаёт только значения из того же перечня
      pages: raw.pages,
      copiesTotal: raw.copiesTotal,
      description: raw.description,
    },
  };
}

// Параметры запроса — snake_case, как в контракте списка
export function buildBookQuery({ query, genre, availableOnly, sort, page }: SearchParams) {
  return { q: query.trim(), genre, available_only: availableOnly ? 'true' : '', sort, page, size: PAGE_SIZE };
}

export async function searchBooks(params: SearchParams, signal?: AbortSignal): Promise<SearchResult> {
  const [data, authors] = await Promise.all([
    request('/books', { params: buildBookQuery(params), signal }) as Promise<RawPage>,
    listAuthors(signal),
  ]);
  return { books: data.items.map((raw) => toBook(raw, authors)), total: data.total };
}

export async function getBook(id: string, signal?: AbortSignal): Promise<BookView> {
  if (!/^\d+$/.test(id)) throw new ApiError('Некорректный идентификатор', 'http', 404);
  const [raw, authors] = await Promise.all([request(`/books/${id}`, { signal }) as Promise<RawBook>, listAuthors(signal)]);
  return toBookView(raw, authors);
}

export async function createBook(draft: BookDraft, signal?: AbortSignal): Promise<{ id: string }> {
  const raw = (await request('/books', { method: 'POST', json: draft, signal })) as RawBook;
  return { id: String(raw.id) };
}

export async function updateBook(id: string, draft: BookDraft, signal?: AbortSignal): Promise<{ id: string }> {
  const raw = (await request(`/books/${id}`, { method: 'PATCH', json: draft, signal })) as RawBook;
  return { id: String(raw.id) };
}
