import { createContext, useContext, useMemo, useState } from 'react';
import type { ReactNode } from 'react';

export interface User {
  name: string;
}

interface AuthValue {
  user: User | null;
  login: (name: string) => void;
  logout: () => void;
}

const KEY = 'booknest:user';
const AuthContext = createContext<AuthValue | null>(null);

function loadUser(): User | null {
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

function persist(user: User | null): void {
  try {
    if (user) localStorage.setItem(KEY, JSON.stringify(user));
    else localStorage.removeItem(KEY);
  } catch {
    // не критично
  }
}

// ЗАГЛУШКА: настоящая авторизация (токены, сервер) — в ЛР 9
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(loadUser);
  const value = useMemo<AuthValue>(
    () => ({
      user,
      login: (name) => {
        const next = { name: name.trim() };
        persist(next);
        setUser(next);
      },
      logout: () => {
        persist(null);
        setUser(null);
      },
    }),
    [user],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth вне AuthProvider');
  return value;
}
