import { useMemo, useSyncExternalStore } from 'react';
import type { WishItem } from '../../shared/types';
import { getWishlist, subscribe, toggleWishItem } from './store';

export interface Wishlist {
  items: readonly WishItem[];
  ids: ReadonlySet<string>; // производное значение: вычисляется, а не хранится
  toggle: (book: WishItem) => void;
}

export function useWishlist(): Wishlist {
  const items = useSyncExternalStore(subscribe, getWishlist);
  const ids = useMemo(() => new Set(items.map((item) => item.id)), [items]);
  return { items, ids, toggle: toggleWishItem };
}
