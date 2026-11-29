// Iteration 78 walk: walk.mjs of i77 (90 s of Stillwater's A2 route at high, 1920x1080) with node builds and pipeline
// creations counted from page start, not from the walk: every one after `ready` is recorded with its material, object,
// camera, whether three was inside `compileAsync` (`_precompilationState`) and a short stack.
// Usage: BUILD=before|after node walk78.mjs [tag] [--seconds 90]
import { execSync } from 'node:child_process';
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Label, Out, Scenario, launch, loadAverage, sleep, startPreview, stopPreview } from './common.mjs';

const argv = process.argv.slice(2);
const secIndex = argv.indexOf('--seconds');
const seconds = secIndex >= 0 ? Number(argv[secIndex + 1]) : 90;
const tag = argv.find((a, i) => !a.startsWith('--') && (secIndex < 0 || i !== secIndex + 1)) ?? 'w1';
const Route = [[200, 1168], [250, 1100], [280, 1060], [310, 1030], [340, 990], [368, 942], [450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070]];

const preview = await startPreview();
const browser = await launch();
const load = { start: loadAverage() };
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 300)); });
  await page.addInitScript(() => {
    const st = { readyAt: null, readyFrame: null, counts: { before: {}, after: {} }, events: [], walk: null };
    window.__w78 = st;
    let renderer = null;
    const frame = () => window.__engine?.engine.frameIndex ?? -1;
    const stack = () => (new Error().stack ?? '').split('\n').slice(3, 40).map((l) => l.trim().replace(/^at /, '').replace(/ \(.*$/, '').replace(/https?:\/\/[^ ]*/, '')).filter((l) => l && !l.startsWith('new Promise') && !l.startsWith('Array.')).slice(0, 18).join(' < ');
    const record = (kind, extra) => {
      const after = st.readyAt !== null;
      const warm = renderer?._precompilationState != null;
      const key = `${kind}${warm ? ':warm' : ''}`;
      const bucket = after ? st.counts.after : st.counts.before;
      bucket[key] = (bucket[key] ?? 0) + 1;
      if (st.walk) st.walk[key] = (st.walk[key] ?? 0) + 1;
      if (after && st.events.length < 400) st.events.push({ t: +(performance.now() - st.readyAt).toFixed(0), frame: frame(), walk: !!st.walk, kind, warm, ...extra(), stack: stack() });
    };
    for (const [name, kind] of [['createRenderPipeline', 'pipe'], ['createRenderPipelineAsync', 'pipeAsync'], ['createComputePipeline', 'cpipe'], ['createComputePipelineAsync', 'cpipeAsync']]) {
      const inner = GPUDevice.prototype[name];
      GPUDevice.prototype[name] = function (d) { record(kind, () => ({ label: d?.label ?? '' })); return inner.apply(this, arguments); };
    }
    const watcher = setInterval(() => {
      const engine = window.__engine?.engine;
      if (!engine) return;
      clearInterval(watcher);
      renderer = engine.renderer;
      renderer.debug.onNodeBuilderCreated = (builder, ro) => record(ro?.isComputeNode ? 'cnode' : 'node', () => {
        if (!ro || !ro.material) return { what: ro?.constructor?.name ?? '?' };
        const o = ro.object, m = ro.material;
        const path = []; for (let p = o; p && path.length < 4; p = p.parent) path.push(`${p.type}:${p.name || '-'}`);
        return { mat: `${m.type}:${m.name || '-'}${m.isShadowPassMaterial ? ':shadow' : ''}`, obj: path.join(' / '), inst: o.isInstancedMesh ? o.count : 0, attrs: Object.keys(o.geometry?.attributes ?? {}).join(','), cam: ro.camera?.type, ctx: ro.context?.stateKey };
      });
      void engine.ready.then(() => { st.readyAt = performance.now(); st.readyFrame = engine.frameIndex; });
    }, 2);
  });
  const url = new URL('/', preview.base);
  for (const [k, v] of Object.entries({ debug: '1', autostart: '1', scenario: Scenario, trace: '1' })) url.searchParams.set(k, v);
  const t0 = Date.now();
  await page.goto(url.href, { waitUntil: 'domcontentloaded', timeout: 180_000 });
  await page.waitForFunction(() => window.__w78?.readyAt !== null, null, { timeout: 180_000, polling: 20 });
  const readySeconds = await page.evaluate(() => window.__w78.readyAt / 1000);
  const atReady = await page.evaluate(() => ({ tier: window.__engine.engine.quality, frame: window.__w78.readyFrame }));
  await page.evaluate(() => { const b = window.__engine; if (b.engine.quality !== 'high') b.setQuality('high'); });
  await page.evaluate(async () => {
    const g = window.__game, e = window.__engine.engine;
    await g.systems.terrain.settled(60_000);
    await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
  });
  await sleep(3000);
  const settledAfterReady = await page.evaluate(() => ({ ...window.__w78.counts.after }));
  load.walkStart = loadAverage();
  const walk = await page.evaluate(async ({ seconds, route }) => {
    const g = window.__game, b = window.__engine, e = b.engine;
    const p = g.game.player.state;
    const st = window.__w78;
    st.walk = {};
    const t0 = performance.now();
    g.input.inject('move', { x: 0, y: 1 });
    const log = [];
    let wp = 0;
    while (performance.now() - t0 < seconds * 1000) {
      const t = await new Promise((r) => requestAnimationFrame(r));
      const pos = p.position;
      while (wp < route.length && Math.hypot(route[wp][0] - pos.x, route[wp][1] - pos.z) < 6) wp++;
      if (wp < route.length) {
        const [x, z] = route[wp];
        p.yaw = Math.atan2(-(x - pos.x), -(z - pos.z));
      } else g.input.inject('move', null);
      log.push([t - t0, e.frameIndex]);
    }
    g.input.inject('move', null);
    const counts = st.walk;
    st.walk = null;
    const spikes = [];
    for (let i = 1; i < log.length; i++) {
      const gap = log[i][0] - log[i - 1][0];
      if (gap >= 50) spikes.push({ at: +log[i][0].toFixed(0), ms: +gap.toFixed(1), frame: log[i][1] });
    }
    const intervals = log.slice(1).map((r, i) => r[0] - log[i][0]).sort((a, b) => a - b);
    return { frames: log.length, wpReached: wp, counts, spikes50: spikes.length, over33: intervals.filter((x) => x > 33.3).length, median: intervals[Math.floor(intervals.length / 2)], max: intervals.at(-1), spikes };
  }, { seconds, route: Route });
  load.end = loadAverage();
  const final = await page.evaluate(() => ({ after: window.__w78.counts.after, before: window.__w78.counts.before, events: window.__w78.events, bridge: typeof window.__engine.compiles === 'function' ? window.__engine.compiles() : null }));
  const result = { build: Label, tag, readySeconds, atReady, load, errors: errors.slice(0, 20), settledAfterReady, ...walk, ...final };
  await writeFile(join(Out, `walk78-${Label}-${tag}.json`), JSON.stringify(result, null, 1));
  const fmt = (o) => Object.entries(o ?? {}).map(([k, v]) => `${k} ${v}`).join(', ') || 'none';
  console.log(`[${Label}/${tag}] ready ${readySeconds.toFixed(2)} s · loading: ${fmt(final.before)} · after ready: ${fmt(final.after)} · walk: ${fmt(walk.counts)} · spikes>=50 ${walk.spikes50} · >33 ${walk.over33} · max ${walk.max?.toFixed(1)} · wp ${walk.wpReached}/${Route.length} · load ${load.start} | ${load.end} · errors ${errors.length}`);
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
}
