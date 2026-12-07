import type { Book } from '../../shared/types';
import { BookCard } from './BookCard';

interface BookListProps {
  books: readonly Book[];
  wishedIds: ReadonlySet<string>;
  onToggle: (book: Book) => void;
}

export function BookList({ books, wishedIds, onToggle }: BookListProps) {
  return (
    <div className="grid">
      {books.map((book) => (
        <BookCard key={book.id} book={book} wished={wishedIds.has(book.id)} onToggle={onToggle} />
      ))}
    </div>
  );
}
