import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react()],
  server: {
    // собственный backend (ЛР 7) слушает :8000; пока его роль играет server-stub/server.mjs
    proxy: { '/api': 'http://localhost:8000' },
  },
});
