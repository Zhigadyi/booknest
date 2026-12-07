import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { Button } from '../../shared/ui/Button';
import { Field } from '../../shared/ui/Field';

const loginSchema = z.object({
  name: z.string().trim().min(2, 'Введите имя — минимум 2 символа').max(50, 'Не длиннее 50 символов'),
});
type LoginValues = z.infer<typeof loginSchema>;

interface LoginFormProps {
  onLogin: (name: string) => void;
}

// ЗАГЛУШКА: пароля нет, сервер не вызывается
export function LoginForm({ onLogin }: LoginFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginValues>({ resolver: zodResolver(loginSchema), defaultValues: { name: '' } });

  return (
    <form className="form" noValidate onSubmit={handleSubmit((values) => onLogin(values.name))}>
      <Field id="login-name" label="Как к вам обращаться" error={errors.name?.message}>
        {(control) => <input className="form__control" type="text" autoComplete="nickname" {...control} {...register('name')} />}
      </Field>
      <p className="form__actions">
        <Button type="submit">Войти</Button>
      </p>
    </form>
  );
}
