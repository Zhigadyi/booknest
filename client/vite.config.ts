import react from '@vitejs/plugin-react';
import { defineConfig, loadEnv } from 'vite';

// Адрес backend для dev-прокси берётся из окружения (.env, см. .env.example) — в коде его нет.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', 'VITE_');
  const target = env.VITE_DEV_PROXY_TARGET;
  return {
    plugins: [react()],
    server: {
      // браузер ходит на свой origin (/api/...), Vite пересылает запрос backend'у: кросс-доменных запросов нет
      proxy: target ? { '/api': { target, changeOrigin: true } } : undefined,
    },
  };
});
