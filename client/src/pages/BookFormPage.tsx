import { useCallback } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { listAuthors } from '../api/authors';
import { createBook, getBook, updateBook } from '../api/books';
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

  // Авторы нужны для выбора; в режиме редактирования заодно грузится сама книга
  const loader = useCallback(
    async (signal: AbortSignal) => ({
      authors: await listAuthors(signal),
      book: mode === 'edit' ? await getBook(bookId, signal) : null,
    }),
    [bookId, mode],
  );
  const loaded = useFetch(loader);

  // после успеха — переход на созданную/изменённую запись; ошибки пробрасываются форме
  const save = async (draft: BookDraft): Promise<void> => {
    const saved = mode === 'edit' ? await updateBook(bookId, draft) : await createBook(draft);
    navigate(`/books/${encodeURIComponent(saved.id)}`);
  };

  if (loaded.loading) return <Spinner label="Загрузка… Получаем данные для формы" />;
  if (loaded.error) {
    const { title, hint } = errorText(loaded.error);
    return <ErrorBox title={title} hint={hint} onRetry={loaded.error.status === 404 ? undefined : loaded.retry} />;
  }
  return (
    <>
      <nav aria-label="Хлебные крошки">
        <Link to={mode === 'edit' ? `/books/${encodeURIComponent(bookId)}` : '/books'}>← Назад</Link>
      </nav>
      <h1>{mode === 'create' ? 'Добавить книгу' : 'Редактировать книгу'}</h1>
      <BookForm key={bookId || 'new'} mode={mode} authors={loaded.data?.authors ?? []} defaultValues={loaded.data?.book?.draft ?? {}} onSubmit={save} />
    </>
  );
}
