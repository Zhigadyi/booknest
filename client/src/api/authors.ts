import type { Author } from '../shared/types';
import { request } from './client';

interface RawAuthor {
  id: number;
  name: string;
}
interface RawPage<T> {
  items: T[];
}

// Справочник авторов нужен и списку (имя по authorId), и форме (выбор автора); size=100 — максимум страницы на сервере
export async function listAuthors(signal?: AbortSignal): Promise<Author[]> {
  const page = (await request('/authors', { params: { size: 100, sort: 'name' }, signal })) as RawPage<RawAuthor>;
  return page.items.map(({ id, name }) => ({ id, name }));
}
