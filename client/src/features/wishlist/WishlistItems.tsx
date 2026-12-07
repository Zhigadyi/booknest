import type { WishItem } from '../types';
import { Badge } from './Badge';
import { Button } from './Button';
import { EmptyState } from './EmptyState';

interface WishlistPanelProps {
  items: readonly WishItem[];
  onRemove: (item: WishItem) => void;
}

export function WishlistPanel({ items, onRemove }: WishlistPanelProps) {
  return (
    <section className="section" aria-labelledby="wishlist-title" id="wishlist">
      <h2 className="section__title" id="wishlist-title">
        Мой список <Badge tone="accent">{items.length}</Badge>
      </h2>
      {items.length === 0 ? (
        <EmptyState title="Список пуст" hint="Нажмите «Хочу прочитать» на карточке книги." />
      ) : (
        <ul className="wishlist">
          {items.map((item) => (
            <li className="wishlist__item" key={item.id}>
              <span className="wishlist__text">{[item.title, item.author].filter(Boolean).join(' — ')}</span>
              <Button variant="secondary" label={`Удалить из списка: ${item.title}`} onClick={() => onRemove(item)}>
                Удалить
              </Button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
