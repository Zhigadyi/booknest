import { COVERS_BASE, GENRES, MIN_QUERY, PAGE_SIZE } from '../shared/config';
import { ApiError, isAbortError } from '../shared/lib/errors';
import type { Book, BookView, SearchParams, SearchResult } from '../shared/types';
import { request } from './client';
import { getLibraryBook } from './library';

// Форма ответа Open Library по документации; все поля необязательны — читаем защитно
interface RawDoc {
  key?: string;
  title?: string;
  author_name?: string[];
  first_publish_year?: number;
  cover_i?: number;
  ratings_average?: number;
  has_fulltext?: boolean;
}
interface RawSearch {
  numFound?: number;
  docs?: RawDoc[];
}

export function coverUrl(coverId: number | null, size: 'S' | 'M' | 'L' = 'M'): string | null {
  return coverId !== null && Number.isInteger(coverId) && coverId > 0 ? `${COVERS_BASE}/b/id/${coverId}-${size}.jpg` : null;
}

export function buildQuery({ query, genre, onlyFulltext }: Pick<SearchParams, 'query' | 'genre' | 'onlyFulltext'>): string {
  let q = query.trim();
  const subject = GENRES.find((item) => item.id === genre)?.subject;
  if (subject) q += ` subject:"${subject}"`;
  if (onlyFulltext) q += ' has_fulltext:true';
  return q;
}

function mapDoc(doc: RawDoc & { key: string; title: string }): Book {
  return {
    id: doc.key.split('/').pop() ?? doc.key,
    title: doc.title,
    author: doc.author_name?.length ? doc.author_name.slice(0, 2).join(', ') : 'Автор не указан',
    year: Number.isInteger(doc.first_publish_year) ? (doc.first_publish_year ?? null) : null,
    rating: typeof doc.ratings_average === 'number' ? doc.ratings_average : null,
    cover: Number.isInteger(doc.cover_i) ? (doc.cover_i ?? null) : null,
    fulltext: doc.has_fulltext === true,
  };
}

export async function searchBooks(params: SearchParams, signal?: AbortSignal): Promise<SearchResult> {
  if (params.query.trim().length < MIN_QUERY) return { books: [], total: 0 };
  // граница доверия: JSON приводим к описанному выше интерфейсу, обязательные поля проверяем ниже
  const data = (await request('/search.json', {
    params: {
      q: buildQuery(params),
      page: params.page,
      limit: PAGE_SIZE,
      sort: params.sort,
      fields: 'key,title,author_name,first_publish_year,cover_i,ratings_average,has_fulltext',
    },
    signal,
  })) as RawSearch;

  const books: Book[] = [];
  for (const doc of data.docs ?? []) {
    if (doc.key && doc.title) books.push(mapDoc({ ...doc, key: doc.key, title: doc.title }));
  }
  return { books, total: Number(data.numFound) || 0 };
}

// ---- детали ----
const WORK_ID = /^OL\d+W$/;
export const isWorkId = (id: string): boolean => WORK_ID.test(id);

interface RawWork {
  title?: string;
  description?: string | { value?: string };
  subjects?: string[];
  covers?: number[];
  first_publish_date?: string;
  authors?: { author?: { key?: string } }[];
}
interface RawRatings {
  summary?: { average?: number; count?: number };
}

async function getOpenLibraryBook(id: string, signal?: AbortSignal): Promise<BookView> {
  // независимые запросы — параллельно; рейтинг необязателен, его сбой не ломает страницу
  const [work, ratings] = (await Promise.all([
    request(`/works/${id}.json`, { signal }),
    request(`/works/${id}/ratings.json`, { signal }).catch((error: unknown) => {
      if (isAbortError(error)) throw error;
      return null;
    }),
  ])) as [RawWork, RawRatings | null];

  const keys = (work.authors ?? []).map((entry) => entry.author?.key).filter((key): key is string => Boolean(key)).slice(0, 3);
  const settled = await Promise.allSettled(keys.map((key) => request(`${key}.json`, { signal })));
  if (signal?.aborted) throw new DOMException('Aborted', 'AbortError');
  const authors = settled.flatMap((item) =>
    item.status === 'fulfilled' && typeof (item.value as { name?: unknown }).name === 'string' ? [(item.value as { name: string }).name] : [],
  );

  const description = typeof work.description === 'string' ? work.description : (work.description?.value ?? '');
  const year = Number(/\d{4}/.exec(work.first_publish_date ?? '')?.[0]);
  const average = ratings?.summary?.average;
  const facts = [
    { label: 'Автор', value: authors.join(', ') || 'Не указан' },
    { label: 'Первая публикация', value: work.first_publish_date ?? 'Неизвестно' },
    { label: 'Рейтинг', value: ratings?.summary?.count && typeof average === 'number' ? `★ ${average.toFixed(1)} (${ratings.summary.count})` : 'Нет оценок' },
  ];
  return {
    id,
    source: 'openlibrary',
    title: work.title ?? 'Без названия',
    description,
    authors,
    cover: Number.isInteger(work.covers?.[0]) ? (work.covers?.[0] ?? null) : null,
    facts,
    tags: (work.subjects ?? []).slice(0, 8).map(String),
    draft: { title: work.title ?? '', author: authors.join(', '), description: description.slice(0, 2000), ...(Number.isInteger(year) ? { year } : {}) },
  };
}

// Диспетчер: OL…W — Open Library, число — собственный API, остальное — 404 без запроса
export async function getBook(id: string, signal?: AbortSignal): Promise<BookView> {
  if (isWorkId(id)) return getOpenLibraryBook(id, signal);
  if (/^\d+$/.test(id)) return getLibraryBook(id, signal);
  throw new ApiError('Некорректный идентификатор', 'http', 404);
}
