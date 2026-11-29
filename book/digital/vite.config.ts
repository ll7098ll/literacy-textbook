import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// 원고(../content)와 공용 색 약속(../shared)을 종이책 빌드와 함께 쓴다.
export default defineConfig({
  base: './',
  plugins: [react()],
  server: { fs: { allow: ['..'] } },
  build: { outDir: '../out/digital', emptyOutDir: true },
});
