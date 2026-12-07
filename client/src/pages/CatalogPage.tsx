import { useMemo, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { FiltersPanel } from '../features/catalog/FiltersPanel';
import { DEFAULT_FILTERS, hasActiveFilters, totalPages, viewStatus } from '../features/catalog/lib';
import { parseParams, toSearchParams } from '../features/catalog/params';
import type { CatalogParams } from '../features/catalog/params';
import { ResultsView } from '../features/catalog/ResultsView';
import { useBooks } from '../features/catalog/useBooks';
import { useWishlist } from '../features/wishlist/useWishlist';
import { DEBOUNCE_MS } from '../shared/config';
import { useDebouncedValue } from '../shared/hooks/useDebouncedValue';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';
import type { Book, Filters } from '../shared/types';

export function CatalogPage() {
  useDocumentTitle('Каталог');
  // Источник правды — URL: ссылка на отфильтрованный каталог воспроизводит состояние целиком
  const [search, setSearch] = useSearchParams();
  const params = useMemo(() => parseParams(search), [search]);
  const wishlist = useWishlist();
  const resultsRef = useRef<HTMLDivElement>(null);

  const debouncedQuery = useDebouncedValue(params.query, DEBOUNCE_MS);
  const result = useBooks({ ...params, query: debouncedQuery });
  const status = viewStatus(result.loading, result.error, result.books, debouncedQuery);
  const filters: Filters = params;

  const go = (next: CatalogParams, replace = false) => setSearch(toSearchParams(next), { replace });
  // при смене фильтров страница сбрасывается; ввод текста не засоряет историю браузера
  const changeFilters = (next: Filters) => go({ ...next, page: 1 }, next.query !== params.query);
  const goToPage = (page: number) => {
    go({ ...params, page: Math.min(Math.max(1, page), totalPages(result.total)) });
    resultsRef.current?.scrollIntoView({ block: 'start' });
  };

  return (
    <>
      <h1>Каталог книг</h1>
      <section className="section" aria-labelledby="search-title">
        <h2 className="section__title" id="search-title">
          Поиск и фильтры
        </h2>
        <FiltersPanel
          filters={filters}
          loading={status === 'loading'}
          canReset={hasActiveFilters(filters)}
          onChange={changeFilters}
          onReset={() => changeFilters(DEFAULT_FILTERS)}
        />
      </section>
      <section className="section" aria-labelledby="books-title">
        <h2 className="section__title" id="books-title">
          Все книги
        </h2>
        <p aria-live="polite">{status === 'success' ? `Найдено книг: ${result.total}` : ''}</p>
        <div ref={resultsRef} aria-busy={status === 'loading'} data-status={status}>
          <ResultsView
            status={status}
            filters={filters}
            books={result.books}
            total={result.total}
            page={params.page}
            error={result.error}
            wishedIds={wishlist.ids}
            onToggle={(book: Book) => wishlist.toggle(book)}
            onPage={goToPage}
            onRetry={result.retry}
            onReset={() => changeFilters(DEFAULT_FILTERS)}
          />
        </div>
      </section>
    </>
  );
}
