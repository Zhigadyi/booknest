import { useState } from 'react';
import { Link } from 'react-router-dom';
import { listLoans, returnLoan } from '../api/loans';
import { useFetch } from '../shared/hooks/useFetch';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';
import { useCallback } from 'react';
import { ApiError, errorText } from '../shared/lib/errors';
import type { Loan } from '../shared/types';
import { Button } from '../shared/ui/Button';
import { EmptyState } from '../shared/ui/EmptyState';
import { ErrorBox } from '../shared/ui/ErrorBox';
import { Spinner } from '../shared/ui/Spinner';

const STATUS: Record<Loan['status'], string> = { active: 'На руках', overdue: 'Просрочена', returned: 'Возвращена' };
const date = (iso: string): string => new Date(iso).toLocaleDateString('ru-RU');

export function LoansPage() {
  useDocumentTitle('Мои выдачи');
  const fetcher = useCallback((signal: AbortSignal) => listLoans(signal), []);
  const { loading, error, data, retry } = useFetch(fetcher);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  const giveBack = async (loan: Loan) => {
    setBusyId(loan.id);
    setProblem(null);
    try {
      await returnLoan(loan.id);
      retry(); // список перезагружается: статус и число экземпляров обновились на сервере
    } catch (e) {
      const info = e instanceof ApiError ? errorText(e) : { title: 'Ошибка', hint: 'Повторите попытку.' };
      setProblem(`${info.title}. ${info.hint}`);
    } finally {
      setBusyId(null);
    }
  };

  let body;
  if (loading) body = <Spinner label="Загрузка… Получаем выдачи" />;
  else if (error) body = <ErrorBox title={errorText(error).title} hint={errorText(error).hint} onRetry={retry} />;
  else if (!data || data.length === 0)
    body = (
      <EmptyState title="Выдач пока нет" hint="Откройте книгу в каталоге и нажмите «Взять книгу».">
        <Link to="/books">В каталог</Link>
      </EmptyState>
    );
  else
    body = (
      <ul className="wishlist">
        {data.map((loan) => (
          <li className="wishlist__item" key={loan.id}>
            <span className="wishlist__text">
              <Link to={`/books/${loan.bookId}`}>{loan.bookTitle}</Link> — {STATUS[loan.status]}, срок до {date(loan.dueAt)}
            </span>
            {loan.status !== 'returned' ? (
              <Button variant="secondary" label={`Вернуть: ${loan.bookTitle}`} disabled={busyId === loan.id} onClick={() => void giveBack(loan)}>
                Вернуть
              </Button>
            ) : null}
          </li>
        ))}
      </ul>
    );

  return (
    <>
      <h1>Мои выдачи</h1>
      {problem ? <p role="alert">{problem}</p> : null}
      <div aria-busy={loading} data-status={loading ? 'loading' : error ? 'error' : data && data.length ? 'success' : 'empty'}>
        {body}
      </div>
    </>
  );
}
