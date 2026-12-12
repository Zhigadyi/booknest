import react from '@vitejs/plugin-react';
import { loadEnv } from 'vite';
import { defineConfig } from 'vitest/config';

// Адрес backend для dev-прокси берётся из окружения (.env, см. .env.example) — в коде его нет.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'VITE_');
  const target = env.VITE_DEV_PROXY_TARGET;
  return {
    plugins: [react()],
    server: {
      // браузер ходит на свой origin (/api/...), Vite пересылает запрос backend'у: кросс-доменных запросов нет
      proxy: target ? { '/api': { target, changeOrigin: true } } : undefined,
    },
    test: { environment: 'jsdom', globals: false, include: ['src/**/*.ui.test.tsx'], setupFiles: ['src/test/setup.ts'] },
  };
});
