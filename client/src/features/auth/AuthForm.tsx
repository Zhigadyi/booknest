import { zodResolver } from '@hookform/resolvers/zod';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { ApiError, errorText } from '../../shared/lib/errors';
import { Button } from '../../shared/ui/Button';
import { Field } from '../../shared/ui/Field';
import { loginSchema, registerSchema } from './schema';
import type { LoginValues, RegisterValues } from './schema';

// Сообщение для формы по ответу сервера. На вход любая неудача 401 выглядит одинаково (сервер тоже не уточняет причину).
export function authErrorMessage(error: unknown, mode: 'login' | 'register'): string {
  if (!(error instanceof ApiError)) return 'Не удалось выполнить запрос. Повторите попытку.';
  if (mode === 'login' && error.status === 401) return 'Неверный e-mail или пароль';
  if (mode === 'register' && error.status === 409) return 'Пользователь с таким e-mail уже зарегистрирован';
  if (mode === 'register' && error.status === 422) return 'Данные не прошли проверку на сервере: проверьте e-mail и пароль';
  return `${errorText(error).title}. ${errorText(error).hint}`;
}

interface LoginFormProps {
  onSubmit: (values: LoginValues) => Promise<void>;
}

export function LoginForm({ onSubmit }: LoginFormProps) {
  const [formError, setFormError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginValues>({ resolver: zodResolver(loginSchema), defaultValues: { email: '', password: '' } });

  const submit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await onSubmit(values);
    } catch (error) {
      setFormError(authErrorMessage(error, 'login'));
    }
  });

  return (
    <form className="form" noValidate onSubmit={submit}>
      <Field id="login-email" label="E-mail" error={errors.email?.message}>
        {(control) => <input className="form__control" type="email" autoComplete="username" {...control} {...register('email')} />}
      </Field>
      <Field id="login-password" label="Пароль" error={errors.password?.message}>
        {(control) => <input className="form__control" type="password" autoComplete="current-password" {...control} {...register('password')} />}
      </Field>
      {formError ? (
        <p className="form__error" role="alert">
          {formError}
        </p>
      ) : null}
      <p className="form__actions">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Входим…' : 'Войти'}
        </Button>
      </p>
    </form>
  );
}

interface RegisterFormProps {
  onSubmit: (values: RegisterValues) => Promise<void>;
}

export function RegisterForm({ onSubmit }: RegisterFormProps) {
  const [formError, setFormError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterValues>({ resolver: zodResolver(registerSchema), defaultValues: { email: '', fullName: '', password: '' } });

  const submit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await onSubmit(values);
    } catch (error) {
      setFormError(authErrorMessage(error, 'register'));
    }
  });

  return (
    <form className="form" noValidate onSubmit={submit}>
      <Field id="reg-name" label="Имя" error={errors.fullName?.message}>
        {(control) => <input className="form__control" type="text" autoComplete="name" {...control} {...register('fullName')} />}
      </Field>
      <Field id="reg-email" label="E-mail" error={errors.email?.message}>
        {(control) => <input className="form__control" type="email" autoComplete="email" {...control} {...register('email')} />}
      </Field>
      <Field id="reg-password" label="Пароль" hint="От 8 символов, буквы и цифры" error={errors.password?.message}>
        {(control) => <input className="form__control" type="password" autoComplete="new-password" {...control} {...register('password')} />}
      </Field>
      {formError ? (
        <p className="form__error" role="alert">
          {formError}
        </p>
      ) : null}
      <p className="form__actions">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Регистрируем…' : 'Зарегистрироваться'}
        </Button>
      </p>
    </form>
  );
}
