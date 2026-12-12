// Разбор ошибок сервера для формы: 422 — на конкретные поля, 409 — на релевантное поле, остальное — общая ошибка
import { ApiError, errorText } from '../../shared/lib/errors';
import { FIELD_NAMES } from './schema';
import type { BookFieldName } from './schema';

export interface MappedErrors {
  fields: Partial<Record<BookFieldName, string>>;
  form: string | null;
}

// Поле, на которое указывает конфликт 409 (в контракте единственное уникальное поле — ISBN)
export const CONFLICT_FIELD: BookFieldName = 'isbn';

const isFieldName = (value: unknown): value is BookFieldName => FIELD_NAMES.some((name) => name === value);
const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null;

// Единый формат ошибки: { code, message, details: [{ loc: ['body', 'isbn'], msg }], request_id }
function fromValidation(body: unknown): MappedErrors | null {
  const detail = isRecord(body) ? body.details : null;
  if (!Array.isArray(detail)) return null;
  const result: MappedErrors = { fields: {}, form: null };
  for (const entry of detail as unknown[]) {
    if (!isRecord(entry) || typeof entry.msg !== 'string') continue;
    const loc = Array.isArray(entry.loc) ? (entry.loc as unknown[]) : [];
    const field = loc[loc.length - 1];
    if (isFieldName(field)) result.fields[field] ??= entry.msg;
    else result.form = result.form ? `${result.form}; ${entry.msg}` : entry.msg;
  }
  return Object.keys(result.fields).length || result.form ? result : null;
}

export function mapServerErrors(error: unknown): MappedErrors {
  if (!(error instanceof ApiError)) return { fields: {}, form: 'Неизвестная ошибка. Повторите попытку.' };
  if (error.status === 422) {
    const mapped = fromValidation(error.body);
    if (mapped) return mapped;
  }
  if (error.status === 409) {
    const detail = error.serverMessage ?? 'Такая запись уже существует';
    return { fields: { [CONFLICT_FIELD]: detail }, form: null };
  }
  const { title, hint } = errorText(error); // сообщение сервера и request_id уже внутри hint
  return { fields: {}, form: `${title}. ${hint}` };
}
