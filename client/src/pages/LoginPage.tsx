import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../features/auth/AuthContext';
import { LoginForm } from '../features/auth/LoginForm';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';

// state из Navigate имеет тип unknown — сужаем вручную
function returnTo(state: unknown): string {
  const from = typeof state === 'object' && state !== null && 'from' in state ? state.from : null;
  return typeof from === 'string' && from.startsWith('/') ? from : '/wishlist';
}

export function LoginPage() {
  useDocumentTitle('Вход');
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const target = returnTo(location.state);

  if (user) return <Navigate to={target} replace />;
  return (
    <>
      <h1>Вход</h1>
      <p>Это заглушка: пароль не нужен, сервер не вызывается. Настоящая авторизация появится в ЛР 9.</p>
      <LoginForm
        onLogin={(name) => {
          login(name);
          navigate(target, { replace: true });
        }}
      />
    </>
  );
}
