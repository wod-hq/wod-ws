// Builds the play game, unminified, with every `@wow-two-games/engine` import resolved into the f26a474 snapshot
// (package exports map reproduced), and fails if any module from the engine working tree reaches the bundle.
// Usage: node build.mjs <outDir>
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { join } from 'node:path';
import { writeFile } from 'node:fs/promises';

const WebRoot = '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.play/engineering/codebase/play.frontend-services/apps/web';
const Work = '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.engine/engineering/codebase/wow-two-games-engine';
const Snap = process.env.SNAP;
const outDir = process.argv[2];
const require = createRequire(join(WebRoot, 'package.json'));
const vite = await import(pathToFileURL(require.resolve('vite')).href);

const stats = { snap: 0, leaked: [] };
const snapshot = () => ({
  name: 'check-engine-snapshot',
  enforce: 'pre',
  resolveId(source) {
    const m = /^@wow-two-games\/engine(?:\/(.*))?$/.exec(source);
    if (!m) return null;
    const sub = m[1];
    if (!sub) return join(Snap, 'src/core/index.ts');
    if (sub === 'vite') return join(Snap, 'vite/preset.mjs');
    if (sub.startsWith('models/')) return join(Snap, sub);
    return join(Snap, 'src', sub, 'index.ts');
  },
  load(id) {
    const path = id.split('?')[0];
    if (path.startsWith(Work + '/src/') || path.startsWith(Work + '/models/')) stats.leaked.push(path);
    if (path.startsWith(Snap)) stats.snap++;
    return null;
  },
});
process.env.VITE_HTTPS = 'false';
const t0 = performance.now();
await vite.build({
  root: WebRoot,
  plugins: [snapshot()],
  worker: { format: 'es', plugins: () => [snapshot()] },
  build: { outDir, emptyOutDir: true, minify: false },
  logLevel: 'warn',
});
await writeFile(join(outDir, 'perf-probe.html'), '<!doctype html><title>GPU info</title>');
console.log(`built in ${((performance.now() - t0) / 1000).toFixed(1)} s into ${outDir}; ${stats.snap} modules from the snapshot; ${stats.leaked.length} from the engine working tree`);
if (stats.leaked.length) { console.log(stats.leaked.slice(0, 20).join('\n')); process.exit(2); }
