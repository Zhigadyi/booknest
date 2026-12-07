// ДВОЙНИК @hookform/resolvers/zod: настоящий zod, упрощённое преобразование ошибок (первая на поле).
import type { ZodTypeAny } from 'zod';

export function zodResolver(schema: ZodTypeAny) {
  return (values: unknown) => {
    const r = schema.safeParse(values);
    const errors: Record<string, { type: string; message: string }> = {};
    if (!r.success) for (const i of r.error.issues) { const k = String(i.path[0] ?? 'root'); errors[k] ??= { type: i.code, message: i.message }; }
    return { values: r.success ? r.data : {}, errors };
  };
}
