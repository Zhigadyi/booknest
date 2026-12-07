import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from '../features/auth/AuthContext';
import { RequireAuth } from '../features/auth/RequireAuth';
import { ThemeProvider } from '../features/theme/ThemeContext';
import { BookDetailsPage } from '../pages/BookDetailsPage';
import { BookFormPage } from '../pages/BookFormPage';
import { CatalogPage } from '../pages/CatalogPage';
import { LoginPage } from '../pages/LoginPage';
import { NotFoundPage } from '../pages/NotFoundPage';
import { WishlistPage } from '../pages/WishlistPage';
import { RootLayout } from './RootLayout';

export function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<RootLayout />}>
              <Route index element={<Navigate to="/books" replace />} />
              <Route path="books" element={<CatalogPage />} />
              <Route path="books/new" element={<BookFormPage mode="create" />} />
              <Route path="books/:bookId" element={<BookDetailsPage />} />
              <Route path="books/:bookId/edit" element={<BookFormPage mode="edit" />} />
              <Route element={<RequireAuth />}>
                <Route path="wishlist" element={<WishlistPage />} />
              </Route>
              <Route path="login" element={<LoginPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
