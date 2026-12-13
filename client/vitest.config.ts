import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

// Отдельный конфиг тестов компонентов: не входит в tsc-сборку приложения (у vitest своя копия типов vite).
export default defineConfig({
  plugins: [react()],
  test: { environment: 'jsdom', globals: false, include: ['src/**/*.ui.test.tsx'], setupFiles: ['src/test/setup.ts'] },
});
