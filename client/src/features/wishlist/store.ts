// Внешнее хранилище списка желаемого: общий для страниц каталога, списка и шапки.
// Это не Context (Context — только для темы и пользователя) и не «глобальная переменная»:
// компоненты подписываются через useSyncExternalStore, а обновления иммутабельны.
import type { WishItem } from '../../shared/types';
import { sanitizeWishlist, toggleWish } from './model';

const KEY = 'booknest:wishlist';

function load(): readonly WishItem[] {
  try {
    return sanitizeWishlist(JSON.parse(localStorage.getItem(KEY) ?? 'null'));
  } catch {
    return []; // битый JSON или недоступное хранилище
  }
}

let items: readonly WishItem[] = load();
const listeners = new Set<() => void>();

export const getWishlist = (): readonly WishItem[] => items;

export function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function toggleWishItem(book: WishItem): void {
  items = toggleWish(items, book);
  try {
    localStorage.setItem(KEY, JSON.stringify(items));
  } catch {
    // квота или приватный режим: список живёт до перезагрузки
  }
  listeners.forEach((listener) => listener());
}
