import { Link } from 'react-router-dom';
import type { Book } from '../../shared/types';
import { Badge } from '../../shared/ui/Badge';
import { Button } from '../../shared/ui/Button';

interface BookCardProps {
  book: Book;
  wished: boolean;
  onToggle: (book: Book) => void;
}

export function BookCard({ book, wished, onToggle }: BookCardProps) {
  const meta = [book.author, book.year].filter((part) => part !== null && part !== '').join(', ');
  const available = book.copiesAvailable > 0;
  return (
    <article className="card">
      <div className="card__cover cover--empty">
        <span className="cover__title">{book.title}</span>
      </div>
      <h3 className="card__title">
        <Link to={`/books/${encodeURIComponent(book.id)}`}>{book.title}</Link>
      </h3>
      <p className="card__meta">{meta}</p>
      <p className="card__badges">
        <Badge tone="accent">{book.genre}</Badge>
        <Badge tone={available ? 'success' : 'accent'}>{available ? `Доступно: ${book.copiesAvailable} из ${book.copiesTotal}` : 'Все экземпляры выданы'}</Badge>
      </p>
      <Button
        variant="secondary"
        pressed={wished}
        label={`${wished ? 'Убрать из списка' : 'Добавить в список'}: ${book.title}`}
        onClick={() => onToggle(book)}
      >
        {wished ? 'В списке' : 'Хочу прочитать'}
      </Button>
    </article>
  );
}
