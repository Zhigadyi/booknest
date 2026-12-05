import { COVERS_BASE, GENRES, MIN_QUERY, PAGE_SIZE } from '../config';
import type { Book, SearchParams, SearchResult } from '../types';
import { request } from './client';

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
