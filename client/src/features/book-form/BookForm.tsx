import { zodResolver } from '@hookform/resolvers/zod';
import { useRef } from 'react';
import type { FormEvent } from 'react';
import { useForm } from 'react-hook-form';
import { GENRES } from '../../shared/config';
import type { Author, BookDraft } from '../../shared/types';
import { Button } from '../../shared/ui/Button';
import { Field } from '../../shared/ui/Field';
import { bookSchema, toDraft } from './schema';
import type { BookFormValues } from './schema';
import { mapServerErrors } from './serverErrors';

export type FormMode = 'create' | 'edit';

interface BookFormProps {
  mode: FormMode;
  defaultValues: Partial<BookFormValues>;
  authors: readonly Author[];
  onSubmit: (draft: BookDraft) => Promise<void>;
}

// Один компонент в двух режимах: создание (пустые значения) и редактирование (предзаполнение)
export function BookForm({ mode, defaultValues, authors, onSubmit }: BookFormProps) {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<BookFormValues>({ resolver: zodResolver(bookSchema), defaultValues, mode: 'onTouched' });

  const submit = handleSubmit(async (values) => {
    try {
      await onSubmit(toDraft(values));
    } catch (error) {
      const { fields, form } = mapServerErrors(error);
      for (const [name, message] of Object.entries(fields)) setError(name as keyof BookFormValues, { type: 'server', message }); // имена полей уже проверены в mapServerErrors
      if (form) setError('root.server', { type: 'server', message: form });
    }
  });

  // Защита от двойной отправки. Флаг в ref срабатывает мгновенно (state обновится только после перерисовки),
  // а стоит он снаружи handleSubmit: иначе второй вызов сбросил бы isSubmitting раньше времени.
  const inFlight = useRef(false);
  const onFormSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (inFlight.current) return;
    inFlight.current = true;
    try {
      await submit(event);
    } finally {
      inFlight.current = false;
    }
  };

  const text = (name: 'title' | 'isbn') => register(name);
  const num = (name: 'year' | 'pages' | 'copiesTotal' | 'authorId') => register(name, { valueAsNumber: true });

  return (
    <form className="form" noValidate onSubmit={(event: FormEvent<HTMLFormElement>) => void onFormSubmit(event)} aria-busy={isSubmitting}>
      {errors.root?.server ? (
        <p className="form__error form__error--box" role="alert">
          {errors.root.server.message}
        </p>
      ) : null}
      <fieldset className="form__group" disabled={isSubmitting}>
        <legend className="form__legend">{mode === 'create' ? 'Новая книга' : 'Редактирование книги'}</legend>
        <Field id="title" label="Название" error={errors.title?.message}>
          {(c) => <input className="form__control" type="text" {...c} {...text('title')} />}
        </Field>
        <Field id="authorId" label="Автор" error={errors.authorId?.message}>
          {(c) => (
            <select className="form__control" {...c} {...num('authorId')}>
              <option value="">— выберите —</option>
              {authors.map((author) => (
                <option key={author.id} value={author.id}>
                  {author.name}
                </option>
              ))}
            </select>
          )}
        </Field>
        <Field id="isbn" label="ISBN-13" hint="Например, 978-0-306-40615-7" error={errors.isbn?.message}>
          {(c) => <input className="form__control" type="text" inputMode="numeric" {...c} {...text('isbn')} />}
        </Field>
        <Field id="year" label="Год издания" error={errors.year?.message}>
          {(c) => <input className="form__control" type="number" {...c} {...num('year')} />}
        </Field>
        <Field id="genre" label="Жанр" error={errors.genre?.message}>
          {(c) => (
            <select className="form__control" {...c} {...register('genre')}>
              <option value="">— выберите —</option>
              {GENRES.map((genre) => (
                <option key={genre.id} value={genre.id}>
                  {genre.label}
                </option>
              ))}
            </select>
          )}
        </Field>
        <Field id="pages" label="Страниц" error={errors.pages?.message}>
          {(c) => <input className="form__control" type="number" {...c} {...num('pages')} />}
        </Field>
        <Field id="copiesTotal" label="Всего экземпляров" error={errors.copiesTotal?.message}>
          {(c) => <input className="form__control" type="number" {...c} {...num('copiesTotal')} />}
        </Field>
        <Field id="description" label="Описание" error={errors.description?.message}>
          {(c) => <textarea className="form__control" rows={4} {...c} {...register('description')} />}
        </Field>
      </fieldset>
      <p className="form__actions">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Сохраняем…' : mode === 'create' ? 'Создать книгу' : 'Сохранить изменения'}
        </Button>
      </p>
    </form>
  );
}
