// Builds the production game, unminified (readable constructor names in trace phases), into the scratchpad.
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { BuildDir, WebRoot, vite } from './common.mjs';

process.env.VITE_HTTPS = 'false';
const start = performance.now();
await vite.build({ root: WebRoot, build: { outDir: BuildDir, emptyOutDir: true, minify: false }, logLevel: 'warn' });
await writeFile(join(BuildDir, 'perf-probe.html'), '<!doctype html><title>GPU info</title>');
console.log(`built in ${((performance.now() - start) / 1000).toFixed(1)} s into ${BuildDir}`);
