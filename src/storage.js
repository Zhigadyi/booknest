const KEY = 'booknest:v2';

export function loadSaved() {
  try {
    return JSON.parse(localStorage.getItem(KEY));
  } catch {
    return null; // битый JSON или недоступное хранилище — начинаем с нуля
  }
}

export function save(state) {
  const { wishlist, query, genre, onlyAvailable, sort } = state;
  try {
    localStorage.setItem(KEY, JSON.stringify({ wishlist, query, genre, onlyAvailable, sort }));
  } catch {
    // квота или приватный режим: приложение продолжает работать без сохранения
  }
}
