// Собственный backend BookNest (реализуется в ЛР 7). Контракт описан в docs/lab6b/api-contract.md
import { GENRES, LIBRARY_API } from '../shared/config';
import type { BookDraft, BookView } from '../shared/types';
import { request } from './client';

interface RawLibraryBook extends BookDraft {
  id: number;
}

export function toBookView(raw: RawLibraryBook): BookView {
  const genre = GENRES.find((item) => item.id === raw.genre)?.label ?? raw.genre;
  const { id, ...draft } = raw;
  return {
    id: String(id),
    source: 'library',
    title: raw.title,
    description: raw.description,
    authors: [raw.author],
    cover: null,
    facts: [
      { label: 'ISBN', value: raw.isbn },
      { label: 'Год издания', value: String(raw.year) },
      { label: 'Жанр', value: genre },
      { label: 'Страниц', value: String(raw.pages) },
      { label: 'Экземпляры', value: `доступно ${raw.copiesAvailable} из ${raw.copiesTotal}` },
    ],
    tags: [],
    draft,
  };
}

const options = { base: LIBRARY_API };

export async function getLibraryBook(id: string, signal?: AbortSignal): Promise<BookView> {
  // граница доверия: форма ответа задана контрактом backend
  return toBookView((await request(`/books/${id}`, { ...options, signal })) as RawLibraryBook);
}

export async function createBook(draft: BookDraft, signal?: AbortSignal): Promise<BookView> {
  return toBookView((await request('/books', { ...options, method: 'POST', json: draft, signal })) as RawLibraryBook);
}

export async function updateBook(id: string, draft: BookDraft, signal?: AbortSignal): Promise<BookView> {
  return toBookView((await request(`/books/${id}`, { ...options, method: 'PUT', json: draft, signal })) as RawLibraryBook);
}
