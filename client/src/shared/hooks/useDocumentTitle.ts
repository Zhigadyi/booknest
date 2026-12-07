import { useEffect } from 'react';

// Заголовок вкладки: единственное место работы с document.title (компоненты к document не обращаются)
export function useDocumentTitle(title: string): void {
  useEffect(() => {
    document.title = `${title} — BookNest`;
  }, [title]);
}
