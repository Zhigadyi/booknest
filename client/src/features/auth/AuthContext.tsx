import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { fetchMe, login as apiLogin, logout as apiLogout, register as apiRegister } from '../../api/auth';
import { session } from '../../shared/lib/session';
import type { AuthUser } from '../../shared/types';

interface AuthValue {
  user: AuthUser | null;
  ready: boolean; // false, пока при запуске проверяется сохранённый токен
  login: (email: string, password: string) => Promise<void>;
  register: (input: { email: string; fullName: string; password: string }) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthValue | null>(null);

// Только пользователь в состоянии; токены — в shared/lib/session, в контекст они не попадают
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [ready, setReady] = useState(() => session.get() === null);
  const navigate = useNavigate();
  const location = useLocation();

  // При запуске: есть токен — спрашиваем сервер, кто это (токен мог просрочиться или быть отозван)
  useEffect(() => {
    if (session.get() === null) return;
    const controller = new AbortController();
    fetchMe(controller.signal)
      .then(setUser)
      .catch(() => undefined) // 401 уже обработан перехватчиком; сетевой сбой — остаёмся гостем
      .finally(() => {
        if (!controller.signal.aborted) setReady(true);
      });
    return () => controller.abort();
  }, []);

  // Сервер отверг токен и обновить его не вышло → сброс и переход на /login с запоминанием страницы
  useEffect(
    () =>
      session.onUnauthorized(() => {
        setUser(null);
        navigate('/login', { replace: true, state: { from: `${location.pathname}${location.search}` } });
      }),
    [navigate, location.pathname, location.search],
  );

  const login = useCallback(async (email: string, password: string) => {
    await apiLogin(email, password);
    setUser(await fetchMe());
  }, []);

  const value = useMemo<AuthValue>(
    () => ({
      user,
      ready,
      login,
      register: apiRegister,
      logout: () => {
        apiLogout();
        setUser(null);
      },
    }),
    [user, ready, login],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth вне AuthProvider');
  return value;
}
