import { Link, NavLink } from 'react-router-dom';
import { useAuth } from '../features/auth/AuthContext';
import { canManageCatalog } from '../features/auth/roles';
import { ThemeToggle } from '../features/theme/ThemeToggle';
import { useWishlist } from '../features/wishlist/useWishlist';
import { Badge } from '../shared/ui/Badge';
import { Button } from '../shared/ui/Button';

// NavLink сам выставляет aria-current="page" и класс active для активного пункта
const linkClass = ({ isActive }: { isActive: boolean }) => (isActive ? 'nav__link nav__link--active' : 'nav__link');

export function Header() {
  const { items } = useWishlist();
  const { user, logout } = useAuth();
  return (
    <header className="site-header">
      <p className="site-header__brand">BookNest</p>
      <nav className="nav" aria-label="Основное меню">
        <ul className="nav__list">
          <li className="nav__item">
            <NavLink className={linkClass} to="/books" end>
              Каталог
            </NavLink>
          </li>
          {canManageCatalog(user) ? (
            <li className="nav__item">
              <NavLink className={linkClass} to="/books/new" end>
                Добавить книгу
              </NavLink>
            </li>
          ) : null}
          {user ? (
            <li className="nav__item">
              <NavLink className={linkClass} to="/loans">
                Мои выдачи
              </NavLink>
            </li>
          ) : null}
          <li className="nav__item">
            <NavLink className={linkClass} to="/wishlist">
              Мой список <Badge tone="accent">{items.length}</Badge>
            </NavLink>
          </li>
        </ul>
      </nav>
      <div className="account">
        <ThemeToggle />
        {user ? (
          <>
            <span className="account__name">{user.fullName}</span>
            <Button variant="secondary" onClick={logout}>
              Выйти
            </Button>
          </>
        ) : (
          <Link className="nav__link" to="/login">
            Войти
          </Link>
        )}
      </div>
    </header>
  );
}
