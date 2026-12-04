// Прикладной слой: конкретные запросы Open Library и приведение ответов к форме приложения
import { COVERS_BASE, GENRES, MIN_QUERY, PAGE_SIZE } from '../config.js';
import { ApiError, isAbortError, request } from './client.js';

const WORK_ID = /^OL\d+W$/;
export const isWorkId = (id) => WORK_ID.test(String(id));
export const coverUrl = (coverId, size = 'M') =>
  Number.isInteger(coverId) && coverId > 0 ? `${COVERS_BASE}/b/id/${coverId}-${size}.jpg` : null;

const idFromKey = (key) => String(key ?? '').split('/').pop();

export function buildSearchParams({ query, genre, onlyAvailable, sort, page }) {
  let q = query.trim();
  const subject = GENRES.find((item) => item.id === genre)?.subject;
  if (subject) q += ` subject:"${subject}"`;
  if (onlyAvailable) q += ' has_fulltext:true';
  return {
    q,
    page,
    limit: PAGE_SIZE,
    sort,
    fields: 'key,title,author_name,first_publish_year,cover_i,ratings_average,has_fulltext',
  };
}

function mapDoc(doc) {
  return {
    id: idFromKey(doc.key),
    title: String(doc.title),
    author: Array.isArray(doc.author_name) && doc.author_name.length ? doc.author_name.slice(0, 2).join(', ') : 'Автор не указан',
    year: Number.isInteger(doc.first_publish_year) ? doc.first_publish_year : null,
    rating: typeof doc.ratings_average === 'number' ? doc.ratings_average : null,
    cover: Number.isInteger(doc.cover_i) ? doc.cover_i : null,
    fulltext: doc.has_fulltext === true,
  };
}

export async function searchBooks(filters, { signal } = {}) {
  if (filters.query.trim().length < MIN_QUERY) return { items: [], total: 0 };
  const data = await request('/search.json', { params: buildSearchParams(filters), signal });
  const items = (data.docs ?? []).filter((doc) => doc.key && doc.title).map(mapDoc);
  return { items, total: Number(data.numFound) || 0 };
}

const descriptionText = (value) => (typeof value === 'string' ? value : value?.value ?? '');

export async function getBookDetails(id, { signal } = {}) {
  if (!isWorkId(id)) throw new ApiError('Некорректный идентификатор', { status: 404, kind: 'http' });

  // независимые запросы — параллельно; рейтинг необязателен, его сбой не ломает страницу
  const [work, ratings] = await Promise.all([
    request(`/works/${id}.json`, { signal }),
    request(`/works/${id}/ratings.json`, { signal }).catch((error) => {
      if (isAbortError(error)) throw error;
      return null;
    }),
  ]);

  const authorKeys = (work.authors ?? []).map((entry) => entry?.author?.key).filter(Boolean).slice(0, 3);
  const settled = await Promise.allSettled(authorKeys.map((key) => request(`${key}.json`, { signal })));
  if (signal?.aborted) throw new DOMException('Aborted', 'AbortError');
  const authors = settled.filter((item) => item.status === 'fulfilled' && item.value?.name).map((item) => item.value.name);

  return {
    id,
    title: String(work.title ?? 'Без названия'),
    description: descriptionText(work.description),
    subjects: Array.isArray(work.subjects) ? work.subjects.slice(0, 8).map(String) : [],
    firstPublished: work.first_publish_date ? String(work.first_publish_date) : '',
    cover: Number.isInteger(work.covers?.[0]) ? work.covers[0] : null,
    authors,
    rating: ratings?.summary?.count ? { average: ratings.summary.average, count: ratings.summary.count } : null,
  };
}
