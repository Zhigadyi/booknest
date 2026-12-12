import { useState } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import { RegisterForm, LoginForm } from '../features/auth/AuthForm';
import { useAuth } from '../features/auth/AuthContext';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';
import { Button } from '../shared/ui/Button';

// state из Navigate имеет тип unknown — сужаем вручную
function returnTo(state: unknown): string {
  const from = typeof state === 'object' && state !== null && 'from' in state ? state.from : null;
  return typeof from === 'string' && from.startsWith('/') && !from.startsWith('//') ? from : '/books';
}

export function LoginPage() {
  const { user, ready, login, register } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const navigate = useNavigate();
  const location = useLocation();
  const target = returnTo(location.state);
  useDocumentTitle(mode === 'login' ? 'Вход' : 'Регистрация');

  if (ready && user) return <Navigate to={target} replace />;
  return (
    <>
      <h1>{mode === 'login' ? 'Вход' : 'Регистрация'}</h1>
      {mode === 'login' ? (
        <LoginForm
          onSubmit={async ({ email, password }) => {
            await login(email, password);
            navigate(target, { replace: true });
          }}
        />
      ) : (
        <RegisterForm
          onSubmit={async (values) => {
            await register(values);
            await login(values.email, values.password); // после регистрации сразу входим
            navigate(target, { replace: true });
          }}
        />
      )}
      <p>
        {mode === 'login' ? 'Нет аккаунта? ' : 'Уже зарегистрированы? '}
        <Button variant="secondary" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
          {mode === 'login' ? 'Зарегистрироваться' : 'Войти'}
        </Button>
      </p>
    </>
  );
}
