import { z } from 'zod';

// Зеркало правил сервера (core/security + schemas/auth.py) — только для быстрой подсказки; решающая проверка на сервере
const hasLetter = (value: string): boolean => /\p{L}/u.test(value);
const hasDigit = (value: string): boolean => /\d/.test(value);
const utf8Bytes = (value: string): number => new TextEncoder().encode(value).length;

const email = z.string().trim().min(1, 'Введите e-mail').email('Похоже на неверный e-mail').max(254, 'Слишком длинный e-mail');

export const loginSchema = z.object({
  email,
  password: z.string().min(1, 'Введите пароль'),
});

export const registerSchema = z.object({
  email,
  fullName: z.string().trim().min(2, 'Минимум 2 символа').max(120, 'Не длиннее 120 символов'),
  password: z
    .string()
    .min(8, 'Минимум 8 символов')
    .refine((value) => utf8Bytes(value) <= 72, 'Слишком длинный пароль (не больше 72 байт)')
    .refine((value) => hasLetter(value) && hasDigit(value), 'Пароль должен содержать буквы и цифры'),
});

export type LoginValues = z.infer<typeof loginSchema>;
export type RegisterValues = z.infer<typeof registerSchema>;
