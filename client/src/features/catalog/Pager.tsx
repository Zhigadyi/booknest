import { Button } from '../../shared/ui/Button';

interface PagerProps {
  page: number;
  pages: number;
  onPrev: () => void;
  onNext: () => void;
}

export function Pager({ page, pages, onPrev, onNext }: PagerProps) {
  return (
    <nav className="pager" aria-label="Страницы результатов">
      <Button variant="secondary" disabled={page <= 1} onClick={onPrev}>
        ← Назад
      </Button>
      <span className="pager__info">
        Страница {page} из {pages}
      </span>
      <Button variant="secondary" disabled={page >= pages} onClick={onNext}>
        Вперёд →
      </Button>
    </nav>
  );
}
