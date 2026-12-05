import { coverUrl } from '../api/books';
import type { Book } from '../types';
import { Badge } from './Badge';
import { Button } from './Button';

interface BookCardProps {
  book: Book;
  wished: boolean;
  onToggle: (book: Book) => void;
}

export function BookCard({ book, wished, onToggle }: BookCardProps) {
  const cover = coverUrl(book.cover);
  const meta = [book.author, book.year].filter((part) => part !== null && part !== '').join(', ');
  return (
    <article className="card">
      <div className={cover ? 'card__cover' : 'card__cover cover--empty'}>
        {cover ? (
          <img className="cover__img" src={cover} alt={`Обложка: ${book.title}`} width={180} height={270} loading="lazy" />
        ) : (
          <span className="cover__title">{book.title}</span>
        )}
      </div>
      <h3 className="card__title">
        <a href={`https://openlibrary.org/works/${encodeURIComponent(book.id)}`} target="_blank" rel="noreferrer">
          {book.title}
        </a>
      </h3>
      <p className="card__meta">{meta}</p>
      <p className="card__badges">
        {book.rating !== null ? <Badge tone="accent">★ {book.rating.toFixed(1)}</Badge> : null}
        {book.fulltext ? <Badge tone="success">Полный текст</Badge> : null}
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
