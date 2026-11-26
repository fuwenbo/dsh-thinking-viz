import { fileURLToPath } from 'node:url';
import { build } from '/tmp/tv-preview/node_modules/esbuild/lib/main.js';

await build({
  entryPoints: [fileURLToPath(new URL('./harness.jsx', import.meta.url))],
  bundle: true,
  format: 'iife',
  platform: 'browser',
  target: ['chrome120'],
  outfile: fileURLToPath(new URL('./bundle.js', import.meta.url)),
  loader: { '.js': 'jsx' },
  nodePaths: ['/tmp/tv-preview/node_modules'],
  logLevel: 'info'
});
