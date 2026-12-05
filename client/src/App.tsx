import { useEffect, useMemo, useRef, useState } from 'react';
import { DEBOUNCE_MS } from './config';
import { ErrorBoundary } from './components/ErrorBoundary';
import { FiltersPanel } from './components/FiltersPanel';
import { Header } from './components/Header';
import { ResultsView } from './components/ResultsView';
import { WishlistPanel } from './components/WishlistPanel';
import { useBookSearch } from './hooks/useBookSearch';
import { useDebouncedValue } from './hooks/useDebouncedValue';
import { DEFAULT_FILTERS, hasActiveFilters, toggleWish, totalPages, viewStatus } from './lib/books';
import { loadSaved, saveState } from './lib/storage';
import type { Book, Filters, WishItem } from './types';

export function App() {
  // Владелец состояния: фильтры, страница и список желаемого живут здесь —
  // их читают сразу три ветки дерева (форма, результаты, шапка/список).
  const [saved] = useState(loadSaved);
  const [filters, setFilters] = useState<Filters>(saved.filters);
  const [page, setPage] = useState(1);
  const [wishlist, setWishlist] = useState<WishItem[]>(saved.wishlist);
  const resultsRef = useRef<HTMLDivElement>(null);

  const debouncedQuery = useDebouncedValue(filters.query, DEBOUNCE_MS);
  const search = useBookSearch({ ...filters, query: debouncedQuery, page });

  useEffect(() => {
    saveState({ wishlist, filters });
  }, [wishlist, filters]);

  // Производные данные вычисляются при рендере и нигде не хранятся
  const wishedIds = useMemo(() => new Set(wishlist.map((item) => item.id)), [wishlist]);
  const status = viewStatus(search.loading, search.error, search.books, debouncedQuery);
  const pages = totalPages(search.total);

  const changeFilters = (next: Filters) => {
    setFilters(next);
    setPage(1);
  };
  const goToPage = (next: number) => {
    setPage(Math.min(Math.max(1, next), pages));
    resultsRef.current?.scrollIntoView({ block: 'start' });
  };
  const toggle = (book: Book) => setWishlist((current) => toggleWish(current, book));
  const remove = (item: WishItem) => setWishlist((current) => toggleWish(current, item));

  return (
    <ErrorBoundary>
      <Header wishCount={wishlist.length} />
      <main className="page" id="main">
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
          <p aria-live="polite">{status === 'success' ? `Найдено книг: ${search.total}` : ''}</p>
          <div ref={resultsRef} aria-busy={status === 'loading'} data-status={status}>
            <ResultsView
              status={status}
              filters={filters}
              books={search.books}
              total={search.total}
              page={page}
              error={search.error}
              wishedIds={wishedIds}
              onToggle={toggle}
              onPage={goToPage}
              onRetry={search.retry}
              onReset={() => changeFilters(DEFAULT_FILTERS)}
            />
          </div>
        </section>
        <WishlistPanel items={wishlist} onRemove={remove} />
      </main>
      <footer className="site-footer">
        <p>&copy; 2026 BookNest — учебный проект.</p>
      </footer>
    </ErrorBoundary>
  );
}
