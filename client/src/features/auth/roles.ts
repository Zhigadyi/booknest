import type { AuthUser } from '../../shared/types';

// Скрытие кнопок — только удобство: настоящая проверка прав выполняется на сервере (403 на любую операцию без роли)
export const canManageCatalog = (user: AuthUser | null): boolean => user?.role === 'librarian';
