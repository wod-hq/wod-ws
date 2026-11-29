// build.mjs with the workspace from $WS (another engine/play snapshot pair). Builds the play game from the clean play snapshot, unminified, with node's own resolution: the snapshot's
// relative `link:` puts @wow-two-games/engine into the clean engine snapshot (8188de6). Fails if any module from either
// working tree reaches the bundle. Usage: node build.mjs <outDir>
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { join } from 'node:path';
import { writeFile } from 'node:fs/promises';

const C = '/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80';
const WebRoot = join(process.env.WS, 'wow-two-games.play/engineering/codebase/play.frontend-services/apps/web');
const W = '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games';
const Work = [join(W, 'wow-two-games.engine/engineering/codebase/wow-two-games-engine'), join(W, 'wow-two-games.play/engineering/codebase/play.frontend-services')];
const outDir = process.argv[2];
const require = createRequire(join(WebRoot, 'package.json'));
const vite = await import(pathToFileURL(require.resolve('vite')).href);
const stats = { engineSnap: 0, playSnap: 0, leaked: [] };
const watch = () => ({
  name: 'check-snapshot-leaks',
  load(id) {
    const path = id.split('?')[0];
    if (Work.some((w) => path.startsWith(w + '/')) && !path.includes('/node_modules/')) stats.leaked.push(path);
    if (path.startsWith(join(process.env.WS, 'wow-two-games.engine'))) stats.engineSnap++;
    if (path.startsWith(join(process.env.WS, 'wow-two-games.play'))) stats.playSnap++;
    return null;
  },
});
process.env.VITE_HTTPS = 'false';
const t0 = performance.now();
await vite.build({ root: WebRoot, plugins: [watch()], worker: { format: 'es', plugins: () => [watch()] }, build: { outDir, emptyOutDir: true, minify: false }, logLevel: 'warn' });
await writeFile(join(outDir, 'perf-probe.html'), '<!doctype html><title>GPU info</title>');
console.log(`built in ${((performance.now() - t0) / 1000).toFixed(1)} s into ${outDir}; ${stats.engineSnap} modules from the engine snapshot, ${stats.playSnap} from the play snapshot; ${stats.leaked.length} from a working tree`);
if (stats.leaked.length) { console.log(stats.leaked.slice(0, 20).join('\n')); process.exit(2); }
