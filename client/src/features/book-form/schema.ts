// Единственное место, где описаны правила валидации формы книги.
// Тип значений выводится из схемы (z.infer); атрибуты required/min/max в разметке не дублируются.
import { z } from 'zod';
import { GENRE_IDS } from '../../shared/config';

const CURRENT_YEAR = new Date().getFullYear();
const NUMBER = { invalid_type_error: 'Введите число', required_error: 'Введите число' };
const stripIsbn = (value: string): string => value.replace(/[-\s]/g, '');

export const bookSchema = z.object({
    title: z.string().trim().min(1, 'Введите название').max(200, 'Не длиннее 200 символов'),
    authorId: z.number({ invalid_type_error: 'Выберите автора', required_error: 'Выберите автора' }).int().min(1, 'Выберите автора'),
    isbn: z.string().trim().refine((value) => /^\d{13}$/.test(stripIsbn(value)), 'ISBN-13: ровно 13 цифр, дефисы допустимы'),
    year: z.number(NUMBER).int('Год — целое число').min(1450, 'Не раньше 1450').max(CURRENT_YEAR, `Не позже ${CURRENT_YEAR}`),
    genre: z.enum(GENRE_IDS, { errorMap: () => ({ message: 'Выберите жанр' }) }),
    pages: z.number(NUMBER).int('Целое число').min(1, 'Минимум 1 страница').max(10000, 'Не больше 10 000'),
    copiesTotal: z.number(NUMBER).int('Целое число').min(1, 'Минимум 1 экземпляр').max(1000, 'Не больше 1000'),
    description: z.string().trim().max(2000, 'Не длиннее 2000 символов'),
  });

export type BookFormValues = z.infer<typeof bookSchema>;
export type BookFieldName = keyof BookFormValues;
export const FIELD_NAMES: readonly BookFieldName[] = [
  'title', 'authorId', 'isbn', 'year', 'genre', 'pages', 'copiesTotal', 'description',
];

// Нормализация перед отправкой: ISBN без дефисов
export const toDraft = (values: BookFormValues): BookFormValues => ({ ...values, isbn: stripIsbn(values.isbn.trim()) });
