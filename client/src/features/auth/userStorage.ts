import type { User } from './AuthContext';

const KEY = 'booknest:user';

export function loadUser(): User | null {
  try {
    const raw: unknown = JSON.parse(localStorage.getItem(KEY) ?? 'null');
    if (typeof raw === 'object' && raw !== null && 'name' in raw && typeof raw.name === 'string' && raw.name.trim()) {
      return { name: raw.name.slice(0, 50) };
    }
  } catch {
    // битый JSON — считаем, что не вошли
  }
  return null;
}

export function saveUser(user: User | null): void {
  try {
    if (user) localStorage.setItem(KEY, JSON.stringify(user));
    else localStorage.removeItem(KEY);
  } catch {
    // не критично
  }
}
