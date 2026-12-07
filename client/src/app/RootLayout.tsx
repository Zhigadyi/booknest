import { Outlet } from 'react-router-dom';
import { ErrorBoundary } from '../shared/ui/ErrorBoundary';
import { Header } from './Header';

// Общий каркас: шапка, область страницы (через вложенные маршруты), подвал
export function RootLayout() {
  return (
    <>
      <a className="skip-link" href="#main">
        Перейти к содержимому
      </a>
      <Header />
      <main className="page" id="main">
        <ErrorBoundary>
          <Outlet />
        </ErrorBoundary>
      </main>
      <footer className="site-footer">
        <p>&copy; 2026 BookNest — учебный проект.</p>
      </footer>
    </>
  );
}
