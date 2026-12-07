import { useCallback } from 'react';
import { Link, useParams } from 'react-router-dom';
import { getBook } from '../api/books';
import { BookDetails } from '../features/book-details/BookDetails';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';
import { useFetch } from '../shared/hooks/useFetch';
import { errorText } from '../shared/lib/errors';
import { ErrorBox } from '../shared/ui/ErrorBox';
import { Spinner } from '../shared/ui/Spinner';

export function BookDetailsPage() {
  // useParams всегда отдаёт строку (или undefined) — приводить к числу нужно осознанно, здесь id остаётся строкой
  const { bookId = '' } = useParams();
  const fetcher = useCallback((signal: AbortSignal) => getBook(bookId, signal), [bookId]);
  const { loading, error, data, retry } = useFetch(fetcher);
  useDocumentTitle(data?.title ?? (error ? 'Книга не найдена' : 'Загрузка…'));

  return (
    <>
      <nav aria-label="Хлебные крошки">
        <Link to="/books">← Каталог</Link>
      </nav>
      {loading ? <Spinner label="Загрузка… Получаем данные о книге" /> : null}
      {error ? <ErrorBox title={errorText(error).title} hint={errorText(error).hint} onRetry={error.status === 404 ? undefined : retry} /> : null}
      {data ? <BookDetails book={data} /> : null}
    </>
  );
}
