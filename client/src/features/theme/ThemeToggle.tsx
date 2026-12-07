import { Button } from '../../shared/ui/Button';
import { useTheme } from './ThemeContext';

export function ThemeToggle() {
  const { theme, toggle } = useTheme();
  return (
    <Button variant="secondary" pressed={theme === 'dark'} label="Тёмная тема" onClick={toggle}>
      {theme === 'dark' ? '🌙 Тёмная' : '☀ Светлая'}
    </Button>
  );
}
