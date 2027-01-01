import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { developmentUrl } from './backend.js';

export default defineConfig({
  plugins: [react()],
  base: '/app/',
  server: { host: '127.0.0.1', proxy: { '/api': developmentUrl } },
  build: { outDir: '../public/app', emptyOutDir: true }
});
