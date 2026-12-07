import { AccountBar } from './AccountBar';
import { Badge } from './Badge';

interface HeaderProps {
  wishCount: number;
}

export function Header({ wishCount }: HeaderProps) {
  return (
    <header className="site-header">
      <p className="site-header__brand">BookNest</p>
      <nav className="nav" aria-label="Основное меню">
        <ul className="nav__list">
          <li className="nav__item">
            <a className="nav__link" href="#main" aria-current="page">
              Каталог
            </a>
          </li>
          <li className="nav__item">
            <a className="nav__link" href="#wishlist">
              Мой список <Badge tone="accent">{wishCount}</Badge>
            </a>
          </li>
        </ul>
      </nav>
      <AccountBar />
    </header>
  );
}
