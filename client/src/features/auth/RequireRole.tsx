import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { EmptyState } from '../../shared/ui/EmptyState';
import { Spinner } from '../../shared/ui/Spinner';
import { useAuth } from './AuthContext';

// Маршруты для библиотекаря: гость — на /login, member — страница «нет доступа»
export function RequireLibrarian() {
  const { user, ready } = useAuth();
  const location = useLocation();
  if (!ready) return <Spinner label="Проверяем вход…" />;
  if (!user) return <Navigate to="/login" replace state={{ from: `${location.pathname}${location.search}` }} />;
  if (user.role !== 'librarian') return <EmptyState title="Недостаточно прав (403)" hint="Управлять каталогом может только библиотекарь." />;
  return <Outlet />;
}
