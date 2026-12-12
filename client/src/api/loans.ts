import type { Loan, LoanStatus } from '../shared/types';
import { request } from './client';

interface RawLoan {
  id: number;
  bookId: number;
  userId: number;
  loanedAt: string;
  dueAt: string;
  returnedAt: string | null;
  status: LoanStatus;
}
interface RawPage {
  items: RawLoan[];
}
interface RawBookTitle {
  title?: string;
}

const toLoan = (raw: RawLoan, bookTitle: string): Loan => ({ ...raw, bookTitle });

// Сервер сам отдаёт member только его выдачи, librarian — все. Названия книг подгружаем по уникальным id (не больше размера страницы)
export async function listLoans(signal?: AbortSignal): Promise<Loan[]> {
  const page = (await request('/loans', { params: { size: 50 }, signal })) as RawPage;
  const ids = [...new Set(page.items.map((loan) => loan.bookId))];
  const titles = new Map<number, string>();
  const settled = await Promise.allSettled(ids.map((id) => request(`/books/${id}`, { signal }) as Promise<RawBookTitle>));
  settled.forEach((result, index) => {
    const id = ids[index];
    if (id !== undefined && result.status === 'fulfilled' && result.value.title) titles.set(id, result.value.title);
  });
  return page.items.map((raw) => toLoan(raw, titles.get(raw.bookId) ?? `Книга №${raw.bookId}`));
}

export async function takeBook(bookId: number): Promise<void> {
  await request('/loans', { method: 'POST', json: { bookId } });
}

export async function returnLoan(loanId: number): Promise<void> {
  await request(`/loans/${loanId}`, { method: 'PATCH', json: { returned: true } });
}
