// Island dev/build config: own deps cache (the shared 5200 cache had React bundled twice inside the R3F chunk), one React + one three.
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../..', import.meta.url));
export default defineConfig({
  root, plugins: [react()], cacheDir: 'node_modules/.vite-island',
  resolve: { dedupe: ['react', 'react-dom', 'three'] },
  optimizeDeps: { entries: ['city-src/island/index.html'], include: ['react', 'react-dom/client', 'react/jsx-dev-runtime', '@react-three/fiber', '@react-three/drei', '@react-three/rapier', 'zustand', 'three'] },
  server: { port: 5207, strictPort: true, host: '127.0.0.1' },
  build: { outDir: process.env.ISL_OUT || 'dist-island', emptyOutDir: true, rollupOptions: { input: fileURLToPath(new URL('./index.html', import.meta.url)) } },
});
