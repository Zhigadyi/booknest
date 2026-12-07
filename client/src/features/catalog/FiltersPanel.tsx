import type { ChangeEvent, FormEvent } from 'react';
import { GENRES, SORTS } from '../../shared/config';
import type { Filters, GenreId, SortId } from '../../shared/types';
import { Button } from '../../shared/ui/Button';
import { Spinner } from '../../shared/ui/Spinner';

interface FiltersPanelProps {
  filters: Filters;
  loading: boolean;
  canReset: boolean;
  onChange: (next: Filters) => void;
  onReset: () => void;
}

// Управляемая форма: значения приходят из App, собственного состояния нет
export function FiltersPanel({ filters, loading, canReset, onChange, onReset }: FiltersPanelProps) {
  return (
    <form className="form form--filters" onSubmit={(event: FormEvent<HTMLFormElement>) => event.preventDefault()}>
      <p className="form__row">
        <label htmlFor="q">Название или автор</label>
        <input
          className="form__control"
          id="q"
          name="q"
          type="search"
          autoComplete="off"
          placeholder="Например, Bulgakov или Dune"
          value={filters.query}
          onChange={(event: ChangeEvent<HTMLInputElement>) => onChange({ ...filters, query: event.target.value })}
        />
        {loading ? <Spinner size="sm" label="Идёт поиск" /> : null}
      </p>
      <p className="form__row">
        <label htmlFor="genre">Жанр</label>
        <select
          className="form__control"
          id="genre"
          name="genre"
          value={filters.genre}
          onChange={(event: ChangeEvent<HTMLSelectElement>) => onChange({ ...filters, genre: event.target.value as GenreId })} // значения option берутся только из GENRES
        >
          <option value="">Все жанры</option>
          {GENRES.map((genre) => (
            <option key={genre.id} value={genre.id}>
              {genre.label}
            </option>
          ))}
        </select>
      </p>
      <p className="form__row">
        <label htmlFor="sort">Сортировка</label>
        <select
          className="form__control"
          id="sort"
          name="sort"
          value={filters.sort}
          onChange={(event: ChangeEvent<HTMLSelectElement>) => onChange({ ...filters, sort: event.target.value as SortId })} // значения option берутся только из SORTS
        >
          {SORTS.map((sort) => (
            <option key={sort.id} value={sort.id}>
              {sort.label}
            </option>
          ))}
        </select>
      </p>
      <p className="form__row form__row--inline">
        <input
          id="only-free"
          name="free"
          type="checkbox"
          checked={filters.onlyFulltext}
          onChange={(event: ChangeEvent<HTMLInputElement>) => onChange({ ...filters, onlyFulltext: event.target.checked })}
        />
        <label htmlFor="only-free">Только с полным текстом</label>
      </p>
      <p className="form__actions">
        <Button variant="secondary" disabled={!canReset} onClick={onReset}>
          Сбросить фильтры
        </Button>
      </p>
    </form>
  );
}
