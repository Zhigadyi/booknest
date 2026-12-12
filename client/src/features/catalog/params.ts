// Состояние каталога живёт в URL: ?q=dune&genre=poetry&available=1&sort=-year&page=2
import { GENRES, SORTS } from '../../shared/config';
import type { Filters } from '../../shared/types';
import { DEFAULT_FILTERS } from './lib';

export interface CatalogParams extends Filters {
  page: number;
}

// URL вводит пользователь — доверять ему нельзя: каждое значение проверяется
export function parseParams(search: URLSearchParams): CatalogParams {
  const page = Number(search.get('page'));
  return {
    query: (search.get('q') ?? '').slice(0, 100),
    genre: GENRES.find((option) => option.id === search.get('genre'))?.id ?? DEFAULT_FILTERS.genre,
    availableOnly: search.get('available') === '1',
    sort: SORTS.find((option) => option.id === search.get('sort'))?.id ?? DEFAULT_FILTERS.sort,
    page: Number.isInteger(page) && page >= 1 ? Math.min(page, 10_000) : 1,
  };
}

// Значения по умолчанию в URL не пишутся — ссылки остаются короткими
export function toSearchParams(params: CatalogParams): URLSearchParams {
  const search = new URLSearchParams();
  if (params.query) search.set('q', params.query);
  if (params.genre) search.set('genre', params.genre);
  if (params.availableOnly) search.set('available', '1');
  if (params.sort) search.set('sort', params.sort);
  if (params.page > 1) search.set('page', String(params.page));
  return search;
}
