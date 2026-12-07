import { WishlistItems } from '../features/wishlist/WishlistItems';
import { useWishlist } from '../features/wishlist/useWishlist';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';

export function WishlistPage() {
  useDocumentTitle('Мой список');
  const wishlist = useWishlist();
  return (
    <>
      <h1>Мой список</h1>
      <WishlistItems items={wishlist.items} onRemove={wishlist.toggle} />
    </>
  );
}
