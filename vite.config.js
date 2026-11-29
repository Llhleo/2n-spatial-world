import { rmSync } from 'node:fs';
import { resolve } from 'node:path';
import { defineConfig } from 'vite';

const studyInputs = {
  world: 'index.html',
  study: 'studies/model-01/index.html',
  review: 'studies/model-01/review.html',
  study02: 'studies/model-02/index.html',
  review02: 'studies/model-02/review.html',
  gardenArt: 'studies/garden-art/index.html'
};

export default defineConfig(({ command, mode }) => {
  const studies = mode === 'studies';
  return {
    server: { host: '0.0.0.0', allowedHosts: ['terminal.local'] },
    build: studies ? {
      outDir: 'dist-studies',
      rollupOptions: { input: studyInputs }
    } : {},
    plugins: command === 'build' && !studies ? [{
      name: 'omit-garden-study-assets',
      writeBundle({ dir }) {
        // Vite copies public/ before writing the bundle. Keep this catalog in
        // the checkout for local study previews and the WSR mirror.
        rmSync(resolve(dir, 'assets/garden-study'), { recursive: true, force: true });
      }
    }] : []
  };
});
