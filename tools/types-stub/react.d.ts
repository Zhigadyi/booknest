// ТОЛЬКО для локальной проверки типов без npm (нет @types/react). В проект не входит:
// настоящая сборка использует @types/react. Заглушка описывает лишь то, что нужно приложению.
declare module 'react' {
  export type ReactNode = string | number | boolean | null | undefined | ReactElement | ReactNode[];
  export interface ReactElement { type: unknown; props: unknown; key: string | null }
  export interface ChangeEvent<T> { target: T; currentTarget: T }
  export interface FormEvent<T = Element> { currentTarget: T; preventDefault(): void }
  export interface RefObject<T> { current: T | null }
  export function useState<S>(init: S | (() => S)): [S, (v: S | ((prev: S) => S)) => void];
  export function useEffect(effect: () => void | (() => void), deps?: readonly unknown[]): void;
  export interface Context<T> { Provider: (props: { value: T; children?: ReactNode }) => ReactElement }
  export function createContext<T>(defaultValue: T): Context<T>;
  export function useContext<T>(ctx: Context<T>): T;
  export function useCallback<F extends (...args: never[]) => unknown>(fn: F, deps: readonly unknown[]): F;
  export function useSyncExternalStore<T>(subscribe: (cb: () => void) => () => void, getSnapshot: () => T): T;
  export function useMemo<T>(factory: () => T, deps: readonly unknown[]): T;
  export function useRef<T>(initial: T | null): RefObject<T>;
  export const StrictMode: (props: { children?: ReactNode }) => ReactElement;
  export class Component<P = unknown, S = unknown> {
    props: Readonly<P>;
    state: S;
    constructor(props: P);
    render(): ReactNode;
  }
}
declare module 'react/jsx-runtime' {
  export namespace JSX {
    type Element = import('react').ReactElement;
    interface ElementClass { render(): import('react').ReactNode }
    interface ElementAttributesProperty { props: unknown }
    interface ElementChildrenAttribute { children: unknown }
    interface IntrinsicAttributes { key?: string | number }
    interface IntrinsicElements { [tag: string]: Record<string, unknown> }
  }
  export function jsx(...args: unknown[]): import('react').ReactElement;
  export function jsxs(...args: unknown[]): import('react').ReactElement;
  export const Fragment: unique symbol;
}
declare module 'react-dom/client' {
  export function createRoot(el: Element): { render(node: import('react').ReactNode): void };
}
declare module '*.css';
