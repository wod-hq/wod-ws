// Builds the game (APP=play, into build-$BUILD) or the studio (APP=studio, into studio-$BUILD), unminified, against the
// isolated engine copy engine-$BUILD/ made by isolate.sh, through a resolve alias.
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { BuildDir, Label, Out, WebRoot, vite } from './common.mjs';

const Engine = '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.engine/engineering/codebase/wow-two-games-engine';
const copy = join(Out, `engine-${Label}`, 'wow-two-games-engine');
const app = process.env.APP ?? 'play';
const root = app === 'studio' ? join(Engine, 'apps/studio') : WebRoot;
const outDir = app === 'studio' ? join(Out, `studio-${Label}`) : BuildDir;
const alias = [
  { find: /^@wow-two-games\/engine$/, replacement: `${copy}/src/core/index.ts` },
  { find: /^@wow-two-games\/engine\/vite$/, replacement: `${Engine}/vite/preset.mjs` },
  { find: /^@wow-two-games\/engine\/models\/(.*)$/, replacement: `${Engine}/models/$1` },
  { find: /^@wow-two-games\/engine\/([a-z]+)$/, replacement: `${copy}/src/$1/index.ts` },
];
process.env.VITE_HTTPS = 'false';
const start = performance.now();
await vite.build({ root, resolve: { alias }, build: { outDir, emptyOutDir: true, minify: false }, logLevel: 'warn' });
if (app === 'play') await writeFile(join(outDir, 'perf-probe.html'), '<!doctype html><title>GPU info</title>');
console.log(`built ${app} in ${((performance.now() - start) / 1000).toFixed(1)} s into ${outDir} against ${copy}`);
