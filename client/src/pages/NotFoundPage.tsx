import { Link } from 'react-router-dom';
import { useDocumentTitle } from '../shared/hooks/useDocumentTitle';
import { EmptyState } from '../shared/ui/EmptyState';

export function NotFoundPage() {
  useDocumentTitle('Страница не найдена');
  return (
    <EmptyState title="Страница не найдена (404)" hint="Такого адреса нет в BookNest.">
      <Link to="/books">Перейти в каталог</Link>
    </EmptyState>
  );
}
