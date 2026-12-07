// ДВОЙНИК react-router-dom v6 для проверки в браузере без npm. Это НЕ настоящая библиотека:
// он воспроизводит только поведение, которое использует приложение (вложенные маршруты, ранжирование
// static > :param > *, Link/NavLink/Navigate/Outlet, useParams/useNavigate/useLocation/useSearchParams).
import { Children, createContext, isValidElement, useContext, useEffect, useMemo, useState } from 'react';
import type { ReactElement, ReactNode } from 'react';

interface Loc { pathname: string; search: string; state: unknown }
type Nav = (to: string, o?: { replace?: boolean; state?: unknown }) => void;
const LocationCtx = createContext<Loc>({ pathname: '/', search: '', state: null });
const NavCtx = createContext<Nav>(() => undefined);
const ParamsCtx = createContext<Record<string, string>>({});
const OutletCtx = createContext<ReactNode>(null);

export function BrowserRouter({ children }: { children?: ReactNode }) {
  const read = (): Loc => ({ pathname: location.pathname, search: location.search, state: history.state?.usr ?? null });
  const [loc, setLoc] = useState<Loc>(read);
  useEffect(() => { const on = () => setLoc(read()); addEventListener('popstate', on); return () => removeEventListener('popstate', on); }, []);
  const navigate = useMemo<Nav>(() => (to, o = {}) => {
    history[o.replace ? 'replaceState' : 'pushState']({ usr: o.state ?? null }, '', to); setLoc(read());
  }, []);
  return <NavCtx.Provider value={navigate}><LocationCtx.Provider value={loc}>{children}</LocationCtx.Provider></NavCtx.Provider>;
}

interface RouteDef { path?: string; index?: boolean; element?: ReactNode; children: RouteDef[] }
export function Route(_: { path?: string; index?: boolean; element?: ReactNode; children?: ReactNode }): ReactElement | null { return null; }

function toDefs(children: ReactNode): RouteDef[] {
  return Children.toArray(children).filter(isValidElement).map((el) => {
    const p = el.props as { path?: string; index?: boolean; element?: ReactNode; children?: ReactNode };
    return { path: p.path, index: p.index, element: p.element, children: toDefs(p.children) };
  });
}
interface Branch { chain: RouteDef[]; params: Record<string, string>; score: number }

function match(defs: RouteDef[], segs: string[], chain: RouteDef[], params: Record<string, string>, score: number): Branch[] {
  const out: Branch[] = [];
  for (const d of defs) {
    const own = d.path ? d.path.split('/').filter(Boolean) : [];
    if (own.length > segs.length) continue;
    const p = { ...params }; let s = score; let ok = true;
    own.forEach((seg, i) => {
      if (seg === '*') { s += 1; return; }
      if (seg.startsWith(':')) { p[seg.slice(1)] = decodeURIComponent(segs[i] ?? ''); s += 3; } else if (seg === segs[i]) s += 10; else ok = false;
    });
    if (!ok) continue;
    const rest = d.path?.endsWith('*') ? [] : segs.slice(own.length);
    const here = [...chain, d];
    if (d.index && rest.length === 0) out.push({ chain: here, params: p, score: s + 2 });
    else if (d.children.length === 0) { if (rest.length === 0 || d.path?.endsWith('*')) out.push({ chain: here, params: p, score: s }); }
    else out.push(...match(d.children, rest, here, p, s));
  }
  return out;
}

export function Routes({ children }: { children?: ReactNode }) {
  const { pathname } = useContext(LocationCtx);
  const defs = useMemo(() => toDefs(children), [children]);
  const best = match(defs, pathname.split('/').filter(Boolean), [], {}, 0).sort((a, b) => b.score - a.score)[0];
  if (!best) return null;
  const tree = best.chain.reduceRight<ReactNode>((inner, d) => <OutletCtx.Provider value={inner}>{d.element ?? <Outlet />}</OutletCtx.Provider>, null);
  return <ParamsCtx.Provider value={best.params}>{tree}</ParamsCtx.Provider>;
}

export function Outlet() { return <>{useContext(OutletCtx)}</>; }
export const useParams = () => useContext(ParamsCtx);
export const useNavigate = () => useContext(NavCtx);
export const useLocation = () => useContext(LocationCtx);
export function useSearchParams(): [URLSearchParams, (next: URLSearchParams, o?: { replace?: boolean }) => void] {
  const { search, pathname } = useContext(LocationCtx); const nav = useContext(NavCtx);
  return [useMemo(() => new URLSearchParams(search), [search]), (next, o) => nav(`${pathname}${next.toString() ? `?${next}` : ''}`, o)];
}
export function Navigate({ to, replace, state }: { to: string; replace?: boolean; state?: unknown }) {
  const nav = useContext(NavCtx); useEffect(() => nav(to, { replace, state }), [nav, to, replace, state]); return null;
}
export function Link({ to, className, children }: { to: string; className?: string; children?: ReactNode }) {
  const nav = useContext(NavCtx);
  return <a href={to} className={className} onClick={(e) => { if (e.button === 0 && !e.metaKey && !e.ctrlKey) { e.preventDefault(); nav(to); } }}>{children}</a>;
}
export function NavLink({ to, end, className, children }: { to: string; end?: boolean; className?: (s: { isActive: boolean }) => string; children?: ReactNode }) {
  const { pathname } = useContext(LocationCtx); const nav = useContext(NavCtx);
  const isActive = end ? pathname === to : pathname === to || pathname.startsWith(`${to}/`);
  return <a href={to} className={className?.({ isActive })} aria-current={isActive ? 'page' : undefined} onClick={(e) => { e.preventDefault(); nav(to); }}>{children}</a>;
}
