// Единственное место, где тема касается DOM и браузерных API (компоненты к ним не обращаются)
import type { Theme } from './ThemeContext';

export const systemPrefersDark = (): boolean => window.matchMedia('(prefers-color-scheme: dark)').matches;

export function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme;
}

const KEY = 'booknest:theme';

export function loadTheme(): Theme | null {
  try {
    const saved = localStorage.getItem(KEY);
    return saved === 'light' || saved === 'dark' ? saved : null;
  } catch {
    return null; // хранилище недоступно
  }
}

export function saveTheme(theme: Theme): void {
  try {
    localStorage.setItem(KEY, theme);
  } catch {
    // не критично
  }
}
