// Вызовы /auth/*: регистрация, вход, текущий пользователь. Токен в заголовок подставляет перехватчик в client.ts.
import { LIBRARY_API } from '../shared/config';
import { session } from '../shared/lib/session';
import type { AuthUser, Role } from '../shared/types';
import { request } from './client';

const options = { base: LIBRARY_API };
const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null;

// Граница доверия: проверяем форму ответа, а не приводим тип вслепую
export function toAuthUser(raw: unknown): AuthUser {
  if (!isRecord(raw) || typeof raw.id !== 'number' || typeof raw.email !== 'string' || typeof raw.fullName !== 'string') {
    throw new Error('Некорректный ответ /auth/me');
  }
  const role: Role = raw.role === 'librarian' ? 'librarian' : 'member'; // неизвестная роль — наименьшие права
  return { id: raw.id, email: raw.email, fullName: raw.fullName, role };
}

export async function register(input: { email: string; fullName: string; password: string }, signal?: AbortSignal): Promise<void> {
  await request('/auth/register', { ...options, method: 'POST', json: input, auth: false, signal });
}

export async function login(email: string, password: string, signal?: AbortSignal): Promise<void> {
  const data = await request('/auth/token', { ...options, method: 'POST', form: { username: email, password }, auth: false, signal });
  if (!isRecord(data) || typeof data.access_token !== 'string' || typeof data.refresh_token !== 'string') {
    throw new Error('Некорректный ответ /auth/token');
  }
  session.set({ access: data.access_token, refresh: data.refresh_token });
}

export async function fetchMe(signal?: AbortSignal): Promise<AuthUser> {
  return toAuthUser(await request('/auth/me', { ...options, signal }));
}

export function logout(): void {
  session.clear();
}
