// ДВОЙНИК react-hook-form v7 для проверки в браузере без npm. Это НЕ настоящая библиотека:
// неуправляемые поля через ref, валидация резолвером при submit, режим onTouched, setError (в т.ч. root.*),
// isSubmitting на время промиса, фокус на первом невалидном поле.
import { useRef, useState } from 'react';

type Err = { type?: string; message?: string };
type Errors = Record<string, Err | Record<string, Err> | undefined>;
type El = HTMLInputElement & HTMLSelectElement & HTMLTextAreaElement;
interface Opts<T> { resolver?: (values: T) => { errors: Errors }; defaultValues?: Partial<T>; mode?: string }

export function useForm<T extends Record<string, unknown>>({ resolver, defaultValues = {}, mode }: Opts<T>) {
  const refs = useRef<Record<string, { el: El | null; num: boolean }>>({});
  const touched = useRef(new Set<string>());
  const [errors, setErrors] = useState<Errors>({});
  const [isSubmitting, setSubmitting] = useState(false);

  const read = (): T => Object.fromEntries(Object.entries(refs.current).map(([k, { el, num }]) => [k, el ? (num ? el.valueAsNumber : el.value) : undefined])) as T;
  const validate = (names?: string[]) => {
    const res = resolver ? (resolver as unknown as (v: T) => { errors: Errors })(read()) : { errors: {} };
    return names ? Object.fromEntries(Object.entries(res.errors).filter(([k]) => names.includes(k))) : res.errors;
  };
  const revalidate = (name: string) => setErrors((prev) => { const { [name]: _drop, ...rest } = prev; return { ...rest, ...validate([name]) }; });

  const register = (name: string, o: { valueAsNumber?: boolean } = {}) => ({
    name,
    ref: (el: El | null) => {
      refs.current[name] = { el, num: Boolean(o.valueAsNumber) };
      const d = (defaultValues as Record<string, unknown>)[name];
      if (el && d !== undefined && d !== null && el.dataset.rhfInit !== '1') { el.value = String(d); el.dataset.rhfInit = '1'; }
    },
    onChange: () => { if (mode === 'onTouched' && touched.current.has(name)) revalidate(name); },
    onBlur: () => { if (mode === 'onTouched') { touched.current.add(name); revalidate(name); } },
  });

  const handleSubmit = (onValid: (v: T) => unknown) => async (e?: { preventDefault(): void }) => {
    e?.preventDefault();
    const found = validate();
    setErrors(found);
    const first = Object.keys(found).find((k) => refs.current[k]?.el);
    if (first) { refs.current[first]?.el?.focus(); return; }
    setSubmitting(true);
    try { await onValid(read()); } finally { setSubmitting(false); }
  };

  const setError = (name: string, err: Err) => setErrors((prev) => {
    if (!name.startsWith('root.')) return { ...prev, [name]: err };
    return { ...prev, root: { ...(prev.root as Record<string, Err> | undefined), [name.slice(5)]: err } };
  });

  return { register, handleSubmit, setError, formState: { errors, isSubmitting } };
}
