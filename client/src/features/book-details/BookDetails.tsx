import { useState } from 'react';
import { Link } from 'react-router-dom';
import { takeBook } from '../../api/loans';
import { ApiError, errorText } from '../../shared/lib/errors';
import type { BookView } from '../../shared/types';
import { Button } from '../../shared/ui/Button';
import { useAuth } from '../auth/AuthContext';
import { canManageCatalog } from '../auth/roles';

interface BookDetailsProps {
  book: BookView;
}

type LoanState = { kind: 'idle' } | { kind: 'busy' } | { kind: 'done' } | { kind: 'error'; text: string };

export function BookDetails({ book }: BookDetailsProps) {
  const { user } = useAuth();
  const [loan, setLoan] = useState<LoanState>({ kind: 'idle' });

  const left = book.copiesAvailable - (loan.kind === 'done' ? 1 : 0); // после выдачи показываем уменьшенное число без перезагрузки

  const take = async () => {
    setLoan({ kind: 'busy' });
    try {
      await takeBook(Number(book.id));
      setLoan({ kind: 'done' });
    } catch (error) {
      const info = error instanceof ApiError ? errorText(error) : { title: 'Ошибка', hint: 'Повторите попытку.' };
      setLoan({ kind: 'error', text: `${info.title}. ${info.hint}` });
    }
  };

  return (
    <article className="book">
      <h1 className="book__title">{book.title}</h1>
      <figure className="book__figure">
        <div className="book__cover cover--empty">
          <span className="cover__title">{book.title}</span>
        </div>
      </figure>
      <div className="book__body">
        <section className="section">
          <h2 className="section__title">О книге</h2>
          <p>{book.description || 'Описание отсутствует.'}</p>
        </section>
        <section className="section">
          <h2 className="section__title">Сведения</h2>
          <dl className="book__facts">
            {book.facts.map((fact) => (
              <div className="book__fact" key={fact.label}>
                <dt>{fact.label}</dt>
                <dd>{fact.value}</dd>
              </div>
            ))}
          </dl>
        </section>
        <section className="section" aria-labelledby="loan-title">
          <h2 className="section__title" id="loan-title">
            Взять книгу
          </h2>
          {user ? (
            <>
              <Button onClick={() => void take()} disabled={loan.kind === 'busy' || loan.kind === 'done' || left < 1}>
                {loan.kind === 'busy' ? 'Оформляем…' : 'Взять книгу'}
              </Button>
              {left < 1 ? <p>Свободных экземпляров нет.</p> : null}
              {loan.kind === 'done' ? (
                <p role="status">
                  Книга выдана. <Link to="/loans">Мои выдачи</Link>
                </p>
              ) : null}
              {loan.kind === 'error' ? <p role="alert">{loan.text}</p> : null}
            </>
          ) : (
            <p>
              <Link to="/login">Войдите</Link>, чтобы взять книгу.
            </p>
          )}
        </section>
        {canManageCatalog(user) ? (
          <p>
            <Link className="button button--secondary" to={`/books/${encodeURIComponent(book.id)}/edit`}>
              Редактировать
            </Link>
          </p>
        ) : null}
      </div>
    </article>
  );
}
