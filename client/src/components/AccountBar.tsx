import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { Button } from './Button';

// Подписан на два контекста: тему и текущего пользователя (заглушка)
export function AccountBar() {
  const { theme, toggle } = useTheme();
  const { user, login, logout } = useAuth();
  return (
    <div className="account">
      <Button variant="secondary" pressed={theme === 'dark'} label="Тёмная тема" onClick={toggle}>
        {theme === 'dark' ? '🌙 Тёмная' : '☀ Светлая'}
      </Button>
      {user ? (
        <>
          <span className="account__name">{user.name}</span>
          <Button variant="secondary" onClick={logout}>
            Выйти
          </Button>
        </>
      ) : (
        <Button variant="secondary" onClick={() => login('Читатель')}>
          Войти
        </Button>
      )}
    </div>
  );
}
