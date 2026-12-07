type Size = 'sm' | 'lg';

interface SpinnerProps {
  label: string;
  size?: Size;
}

export function Spinner({ label, size = 'lg' }: SpinnerProps) {
  return (
    <span className={`spinner spinner--${size}`} role="status">
      <span className="spinner__dot" aria-hidden="true" />
      <span className={size === 'sm' ? 'visually-hidden' : 'spinner__label'}>{label}</span>
    </span>
  );
}
