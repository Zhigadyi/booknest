import type { ReactNode } from 'react';

type Variant = 'primary' | 'secondary';

interface ButtonProps {
  children: ReactNode;
  onClick?: () => void;
  variant?: Variant;
  type?: 'button' | 'submit';
  disabled?: boolean;
  pressed?: boolean;
  label?: string;
}

export function Button({ children, onClick, variant = 'primary', type = 'button', disabled = false, pressed, label }: ButtonProps) {
  const className = variant === 'secondary' ? 'button button--secondary' : 'button';
  return (
    <button className={className} type={type} onClick={onClick} disabled={disabled} aria-pressed={pressed} aria-label={label}>
      {children}
    </button>
  );
}
