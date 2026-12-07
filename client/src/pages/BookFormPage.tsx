import { useCallback } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { getBook } from '../api/books';
import { createBook, updateBook } from '../api/library';
import { BookForm } from '../features/book-form/BookForm';
import type { FormMode } from '../features/book-form/BookForm';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';
import { useFetch } from '../shared/hooks/useFetch';
import { errorText } from '../shared/lib/errors';
import type { BookDraft } from '../shared/types';
import { ErrorBox } from '../shared/ui/ErrorBox';
import { Spinner } from '../shared/ui/Spinner';

interface BookFormPageProps {
  mode: FormMode;
}

export function BookFormPage({ mode }: BookFormPageProps) {
  useDocumentTitle(mode === 'create' ? 'Новая книга' : 'Редактирование');
  const { bookId = '' } = useParams();
  const navigate = useNavigate();

  // в режиме создания загружать нечего (null → запрос не выполняется)
  const loader = useCallback((signal: AbortSignal) => getBook(bookId, signal), [bookId]);
  const existing = useFetch(mode === 'edit' ? loader : null);

  // Книга из Open Library (id вида OL…W) в собственной базе не хранится: «редактирование» создаёт её копию.
  const ownRecord = /^\d+$/.test(bookId);
  // после успеха — переход на созданную/изменённую запись; ошибки пробрасываются форме
  const save = async (draft: BookDraft): Promise<void> => {
    const saved = mode === 'edit' && ownRecord ? await updateBook(bookId, draft) : await createBook(draft);
    navigate(`/books/${encodeURIComponent(saved.id)}`);
  };

  if (existing.loading) return <Spinner label="Загрузка… Получаем данные книги" />;
  if (existing.error) {
    const { title, hint } = errorText(existing.error);
    return <ErrorBox title={title} hint={hint} onRetry={existing.error.status === 404 ? undefined : existing.retry} />;
  }
  return (
    <>
      <nav aria-label="Хлебные крошки">
        <Link to={mode === 'edit' ? `/books/${encodeURIComponent(bookId)}` : '/books'}>← Назад</Link>
      </nav>
      <h1>{mode === 'create' ? 'Добавить книгу' : 'Редактировать книгу'}</h1>
      {mode === 'edit' && !ownRecord ? <p>Это книга из Open Library: сохранение создаст собственную запись в библиотеке BookNest.</p> : null}
      <BookForm key={bookId || 'new'} mode={mode} defaultValues={existing.data?.draft ?? {}} onSubmit={save} />
    </>
  );
}
