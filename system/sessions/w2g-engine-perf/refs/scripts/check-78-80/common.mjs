// Shared setup, as the builders' common.mjs (i78, room, simworld, tier, check-76-77), with every path moved to the
// clean snapshots: the web app and the room server come from the play snapshot (e4e1084), the build from build.mjs.
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { join } from 'node:path';
import { execSync } from 'node:child_process';

export const Out = '/private/tmp/claude-501/-Users-max-Projects-10x-ws-workbench-career-engineering-wow-two-wow-two-ws/01f46cbe-a128-41c1-acea-61177a10163b/scratchpad/phase1/check-78-80';
export const WebRoot = join(Out, 'ws/wow-two-games.play/engineering/codebase/play.frontend-services/apps/web');
export const RoomServerRoot = join(WebRoot, '../room-server');
export const Measure = Out;
export const Label = process.env.BUILD ?? 'check';
export const BuildDir = process.env.I76_BUILD ?? join(Out, 'build');
export const FullHD = { width: 1920, height: 1080 };
export const Scenario = process.env.SCENARIO_ID ?? 'stillwater-walk';

const require = createRequire(join(WebRoot, 'package.json'));
export const { chromium } = require('playwright-core');
export const vite = await import(pathToFileURL(require.resolve('vite')).href);

/** Same Chrome flags as perf/Perf.ts. */
export async function launch() {
  return chromium.launch({
    headless: true,
    channel: 'chrome',
    args: ['--enable-unsafe-webgpu', '--use-angle=metal', '--ignore-gpu-blocklist', '--mute-audio'],
  });
}

export async function startPreview() {
  process.env.VITE_HTTPS = 'false';
  const server = await vite.preview({
    root: WebRoot,
    build: { outDir: BuildDir },
    logLevel: 'warn',
    preview: { host: '127.0.0.1', port: 0, strictPort: true },
  });
  const address = server.httpServer.address();
  return { server, port: address.port, base: `http://127.0.0.1:${address.port}/` };
}

/** Closes the preview, then makes sure nothing still listens on its port. */
export async function stopPreview(preview) {
  try { await preview.server.close(); } catch {}
  try { execSync(`lsof -ti tcp:${preview.port} -sTCP:LISTEN | xargs kill`, { stdio: 'ignore' }); } catch {}
}

export async function jsHeap(page) {
  const session = await page.context().newCDPSession(page);
  try {
    await session.send('Performance.enable');
    const { metrics } = await session.send('Performance.getMetrics');
    const get = (name) => metrics.find((m) => m.name === name)?.value ?? null;
    return { used: get('JSHeapUsedSize'), total: get('JSHeapTotalSize') };
  } finally {
    await session.detach();
  }
}

/** Opens the game and resolves the seconds from navigation to `engine.ready` (as perf/Perf.ts). */
export async function navigate(page, base, params, timeout = 180_000) {
  const url = new URL('/', base);
  for (const [k, v] of Object.entries(params)) url.searchParams.set(k, v);
  await page.addInitScript(() => {
    const ready = new Promise((finish) => {
      const watcher = setInterval(() => {
        const engine = window.__engine;
        if (!engine) return;
        clearInterval(watcher);
        void engine.ready.then(() => finish(performance.now()));
      }, 4);
    });
    Object.defineProperty(window, '__perfReadyAt', { value: ready });
  });
  await page.goto(url.href, { waitUntil: 'domcontentloaded', timeout });
  return page.evaluate((t) => new Promise((finish, reject) => {
    const timer = setTimeout(() => reject(new Error('Game did not become ready.')), t);
    void window.__perfReadyAt.then((at) => { clearTimeout(timer); finish(at / 1000); });
  }), timeout);
}

/** Counts node builds through three's public `renderer.debug.onNodeBuilderCreated` hook. */
export async function countNodeBuilds(page) {
  await page.evaluate(() => {
    const renderer = window.__engine.engine.renderer;
    const state = { total: 0, byFrame: new Map() };
    const previous = renderer.debug.onNodeBuilderCreated;
    renderer.debug.onNodeBuilderCreated = (builder, renderObject) => {
      state.total++;
      const frame = window.__engine.engine.frameIndex;
      state.byFrame.set(frame, (state.byFrame.get(frame) ?? 0) + 1);
      if (previous) previous(builder, renderObject);
    };
    window.__nodeBuilds = state;
  });
}

export const loadAverage = () => execSync('uptime').toString().trim().replace(/.*load averages?: /, '');
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
