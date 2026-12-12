import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { Spinner } from '../../shared/ui/Spinner';
import { useAuth } from './AuthContext';

// Защищённые маршруты: пока проверяется сохранённый токен — индикатор, без пользователя — на /login с возвратом.
// Это удобство интерфейса; данные защищает сервер (401/403), даже если открыть адрес напрямую.
export function RequireAuth() {
  const { user, ready } = useAuth();
  const location = useLocation();
  if (!ready) return <Spinner label="Проверяем вход…" />;
  if (!user) return <Navigate to="/login" replace state={{ from: `${location.pathname}${location.search}` }} />;
  return <Outlet />;
}
