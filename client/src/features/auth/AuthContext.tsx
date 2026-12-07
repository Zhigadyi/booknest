import { createContext, useContext, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { loadUser, saveUser } from './userStorage';

export interface User {
  name: string;
}

interface AuthValue {
  user: User | null;
  login: (name: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthValue | null>(null);

// ЗАГЛУШКА: настоящая авторизация (токены, сервер) — в ЛР 9
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(loadUser);
  const value = useMemo<AuthValue>(
    () => ({
      user,
      login: (name) => {
        const next = { name: name.trim() };
        saveUser(next);
        setUser(next);
      },
      logout: () => {
        saveUser(null);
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
