import { EmptyState } from '../../shared/ui/EmptyState';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { Button } from '../../shared/ui/Button';
import { Spinner } from '../../shared/ui/Spinner';
import { errorText } from '../../shared/lib/errors';
import type { ApiError } from '../../shared/lib/errors';
import type { Book, Filters, ViewStatus } from '../../shared/types';
import { BookList } from './BookList';
import { hasActiveFilters, isValidQuery, totalPages } from './lib';
import { Pager } from './Pager';

interface ResultsViewProps {
  status: ViewStatus;
  filters: Filters;
  books: readonly Book[];
  total: number;
  page: number;
  error: ApiError | null;
  wishedIds: ReadonlySet<string>;
  onToggle: (book: Book) => void;
  onPage: (page: number) => void;
  onRetry: () => void;
  onReset: () => void;
}

// Ровно один блок на экране: загрузка | успех | пусто | ошибка
export function ResultsView(props: ResultsViewProps) {
  const { status, filters, books, total, page, error, wishedIds } = props;

  if (status === 'loading') return <Spinner label="Загрузка… Ищем книги в Open Library" />;
  if (status === 'error' && error) {
    const { title, hint } = errorText(error);
    return <ErrorBox title={title} hint={hint} onRetry={props.onRetry} />;
  }
  if (status === 'success') {
    const pages = totalPages(total);
    return (
      <>
        <BookList books={books} wishedIds={wishedIds} onToggle={props.onToggle} />
        <Pager page={page} pages={pages} onPrev={() => props.onPage(page - 1)} onNext={() => props.onPage(page + 1)} />
      </>
    );
  }
  if (!isValidQuery(filters.query)) {
    return <EmptyState title="Начните поиск" hint="Введите название или автора — минимум 2 символа." />;
  }
  return (
    <EmptyState title="Ничего не найдено" hint="Попробуйте другой запрос, другой жанр или снимите «только с полным текстом».">
      {hasActiveFilters(filters) ? <Button onClick={props.onReset}>Сбросить фильтры</Button> : null}
    </EmptyState>
  );
}
