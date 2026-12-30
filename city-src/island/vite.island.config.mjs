// Island dev/build config: own deps cache (the shared 5200 cache had React bundled twice inside the R3F chunk), one React + one three.
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';
import { readFileSync } from 'node:fs';
const root = fileURLToPath(new URL('../..', import.meta.url));
// Rapier's compat build inlines its 1.4 MB wasm as base64 in the JS (+33% and no streaming compile). For builds, swap that string for
// a fetch of the package's own .wasm file, emitted as a separate hashed asset (the reference ships rapier's wasm as its own file).
const rapierWasmFile = {
  name: 'rapier-wasm-file', apply: 'build', enforce: 'pre',
  transform(code, id) {
    if (!/rapier3d-compat[\\/]rapier\.(es\.js|mjs)$/.test(id)) return null;
    const out = code.replace(/[\w$]+\.toByteArray\("AGFzbQ[A-Za-z0-9+/=]*"\)\.buffer/, 'fetch(__rapierWasm)');
    if (out === code) this.error('rapier-wasm-file: inlined wasm pattern not found (rapier3d-compat changed?)');
    return { code: "import __rapierWasm from './rapier_wasm3d_bg.wasm?url';\n" + out, map: null };
  },
};
// The pages fetch /src/content/site-content.json at runtime; dev serves it from the repo, so copy it into static builds at the same path.
const siteContent = { name: 'site-content', apply: 'build', generateBundle() { this.emitFile({ type: 'asset', fileName: 'src/content/site-content.json', source: readFileSync(new URL('../../src/content/site-content.json', import.meta.url)) }); } };
export default defineConfig({
  root, plugins: [react(), rapierWasmFile, siteContent], cacheDir: 'node_modules/.vite-island',
  resolve: { dedupe: ['react', 'react-dom', 'three'] },
  optimizeDeps: { entries: ['city-src/island/index.html'], include: ['react', 'react-dom/client', 'react/jsx-dev-runtime', '@react-three/fiber', '@react-three/drei', '@react-three/rapier', 'zustand', 'three'] },
  server: { port: 5207, strictPort: true, host: '127.0.0.1' },
  build: { assetsInlineLimit: 0, outDir: process.env.ISL_OUT || 'dist-island', emptyOutDir: true, rollupOptions: { input: ['./index.html', './mixer.html', './ui-preview.html'].map(f => fileURLToPath(new URL(f, import.meta.url))) } },
});
