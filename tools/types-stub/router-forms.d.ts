// ТОЛЬКО для локальной проверки типов без npm: упрощённые описания react-router-dom, react-hook-form
// и @hookform/resolvers. Настоящая сборка использует типы самих пакетов.
declare module 'react-router-dom' {
  import type { ReactNode, ReactElement } from 'react';
  export function BrowserRouter(props: { children?: ReactNode }): ReactElement;
  export function Routes(props: { children?: ReactNode }): ReactElement;
  export function Route(props: { path?: string; index?: boolean; element?: ReactNode; children?: ReactNode }): ReactElement;
  export function Navigate(props: { to: string; replace?: boolean; state?: unknown }): ReactElement;
  export function Outlet(): ReactElement;
  export function Link(props: { to: string; className?: string; children?: ReactNode }): ReactElement;
  export function NavLink(props: { to: string; end?: boolean; className?: (state: { isActive: boolean }) => string; children?: ReactNode }): ReactElement;
  export function useParams(): Readonly<Record<string, string | undefined>>;
  export function useNavigate(): (to: string, options?: { replace?: boolean; state?: unknown }) => void;
  export function useLocation(): { pathname: string; search: string; state: unknown };
  export function useSearchParams(): [URLSearchParams, (next: URLSearchParams, options?: { replace?: boolean; state?: unknown }) => void];
}
declare module 'react-hook-form' {
  import type { FormEvent } from 'react';
  type Path<T> = keyof T & string;
  interface FieldError { type?: string; message?: string }
  export type FieldErrors<T> = { [K in keyof T]?: FieldError } & { root?: Record<string, FieldError | undefined> };
  export interface RegisterOptions { valueAsNumber?: boolean }
  export interface UseFormReturn<T> {
    register: (name: Path<T>, options?: RegisterOptions) => { name: string; onChange: (e: unknown) => unknown; onBlur: (e: unknown) => unknown; ref: (el: unknown) => void };
    handleSubmit: (onValid: (values: T) => unknown) => (event?: FormEvent<HTMLFormElement>) => Promise<void>;
    setError: (name: Path<T> | `root.${string}`, error: FieldError) => void;
    formState: { errors: FieldErrors<T>; isSubmitting: boolean };
  }
  export function useForm<T>(options?: { resolver?: unknown; defaultValues?: Partial<T>; mode?: 'onSubmit' | 'onBlur' | 'onChange' | 'onTouched' | 'all' }): UseFormReturn<T>;
}
declare module '@hookform/resolvers/zod' {
  export function zodResolver(schema: unknown): unknown;
}
