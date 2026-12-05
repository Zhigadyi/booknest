import type { SavedState } from '../types';
import { sanitizeSaved } from './books';

const KEY = 'booknest:v2'; // тот же ключ, что у vanilla-версии: данные ЛР 4 подхватываются

export function loadSaved(): SavedState {
  try {
    return sanitizeSaved(JSON.parse(localStorage.getItem(KEY) ?? 'null'));
  } catch {
    return sanitizeSaved(null); // битый JSON или недоступное хранилище — начинаем с нуля
  }
}

export function saveState(state: SavedState): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch {
    // квота или приватный режим: приложение работает без сохранения
  }
}
