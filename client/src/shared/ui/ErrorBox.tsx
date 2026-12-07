import { Button } from './Button';

interface ErrorBoxProps {
  title: string;
  hint: string;
  onRetry?: () => void;
}

export function ErrorBox({ title, hint, onRetry }: ErrorBoxProps) {
  return (
    <div className="empty" role="alert">
      <p className="empty__title">{title}</p>
      <p className="empty__hint">{hint}</p>
      {onRetry ? <Button onClick={onRetry}>Повторить</Button> : null}
    </div>
  );
}
