// Чистая модель списка желаемого
import type { WishItem } from '../../shared/types';

export const isWished = (wishlist: readonly WishItem[], id: string): boolean => wishlist.some((item) => item.id === id);

// Возвращает новый массив — исходный не меняется
export function toggleWish(wishlist: readonly WishItem[], book: WishItem): WishItem[] {
  if (isWished(wishlist, book.id)) return wishlist.filter((item) => item.id !== book.id);
  return [...wishlist, { id: book.id, title: book.title, author: book.author, year: book.year }];
}

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);
const text = (value: unknown, max: number): string => (typeof value === 'string' ? value.slice(0, max) : '');

// Приводит произвольные данные из localStorage к безопасному виду
export function sanitizeWishlist(raw: unknown): WishItem[] {
  const seen = new Set<string>();
  const result: WishItem[] = [];
  for (const item of Array.isArray(raw) ? (raw as unknown[]) : []) {
    if (!isRecord(item) || typeof item.id !== 'string' || !/^(OL\d+W|\d+)$/.test(item.id) || seen.has(item.id)) continue;
    seen.add(item.id);
    result.push({
      id: item.id,
      title: text(item.title, 300) || item.id,
      author: text(item.author, 300),
      year: typeof item.year === 'number' && Number.isInteger(item.year) ? item.year : null,
    });
  }
  return result;
}
