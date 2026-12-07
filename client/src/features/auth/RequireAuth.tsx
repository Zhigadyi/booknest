import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from './AuthContext';

// Заготовка защищённых маршрутов: без «входа» отправляет на /login и запоминает, куда вернуться.
// Реальная проверка токена на сервере — в ЛР 9.
export function RequireAuth() {
  const { user } = useAuth();
  const location = useLocation();
  if (!user) return <Navigate to="/login" replace state={{ from: `${location.pathname}${location.search}` }} />;
  return <Outlet />;
}
