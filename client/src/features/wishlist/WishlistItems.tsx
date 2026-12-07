import { Link } from 'react-router-dom';
import type { WishItem } from '../../shared/types';
import { Badge } from '../../shared/ui/Badge';
import { Button } from '../../shared/ui/Button';
import { EmptyState } from '../../shared/ui/EmptyState';

interface WishlistItemsProps {
  items: readonly WishItem[];
  onRemove: (item: WishItem) => void;
}

export function WishlistItems({ items, onRemove }: WishlistItemsProps) {
  return (
    <section className="section" aria-labelledby="wishlist-title">
      <h2 className="section__title" id="wishlist-title">
        Мой список <Badge tone="accent">{items.length}</Badge>
      </h2>
      {items.length === 0 ? (
        <EmptyState title="Список пуст" hint="Нажмите «Хочу прочитать» на карточке книги." />
      ) : (
        <ul className="wishlist">
          {items.map((item) => (
            <li className="wishlist__item" key={item.id}>
              <Link className="wishlist__text" to={`/books/${encodeURIComponent(item.id)}`}>
                {[item.title, item.author].filter(Boolean).join(' — ')}
              </Link>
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
