// Сессия: пара токенов и сигнал «сервер не принял токен». Зависит только от переданного хранилища — тестируется без браузера.
// Решение о хранении: оба токена в localStorage. Компромисс (см. docs/security-review.md, п. 9): их может прочитать любой скрипт
// на странице (XSS), зато сессия переживает перезагрузку. Смягчение: в клиенте запрещён dangerouslySetInnerHTML (линтер),
// access живёт 15 минут, токены отправляются только на собственный API, а не на сторонние сервисы.
export interface Tokens {
  access: string;
  refresh: string;
}

export interface StorageLike {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

const KEY = 'booknest:tokens';

function parse(raw: string | null): Tokens | null {
  if (!raw) return null;
  try {
    const value: unknown = JSON.parse(raw);
    if (typeof value === 'object' && value !== null && 'access' in value && 'refresh' in value) {
      const { access, refresh } = value as Record<string, unknown>;
      if (typeof access === 'string' && access && typeof refresh === 'string' && refresh) return { access, refresh };
    }
  } catch {
    // битый JSON — считаем, что не вошли
  }
  return null;
}

export function createSession(storage: StorageLike | null) {
  let memory: Tokens | null = null; // запасной вариант, если хранилище недоступно (приватный режим)
  const unauthorized = new Set<() => void>();

  const read = (): Tokens | null => {
    try {
      return storage ? parse(storage.getItem(KEY)) : memory;
    } catch {
      return memory;
    }
  };
  const write = (tokens: Tokens | null): void => {
    memory = tokens;
    try {
      if (!storage) return;
      if (tokens) storage.setItem(KEY, JSON.stringify(tokens));
      else storage.removeItem(KEY);
    } catch {
      // хранилище недоступно — остаёмся на памяти страницы
    }
  };

  return {
    get: read,
    set: (tokens: Tokens): void => write(tokens),
    setAccess(access: string): void {
      const current = read();
      if (current) write({ ...current, access });
    },
    clear: (): void => write(null),
    // Вызывается, когда сервер отверг токен и обновить его не вышло: интерфейс должен отправить на /login
    onUnauthorized(handler: () => void): () => void {
      unauthorized.add(handler);
      return () => unauthorized.delete(handler);
    },
    notifyUnauthorized(): void {
      write(null);
      unauthorized.forEach((handler) => handler());
    },
  };
}

export type Session = ReturnType<typeof createSession>;

function browserStorage(): StorageLike | null {
  try {
    return typeof localStorage === 'undefined' ? null : localStorage;
  } catch {
    return null;
  }
}

export const session: Session = createSession(browserStorage());
