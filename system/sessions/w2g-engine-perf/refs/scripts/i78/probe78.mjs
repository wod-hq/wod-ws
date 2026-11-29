// Load probe: times markReady's call, the warm-up's compile and draw, and ready, for one build (no walk).
// Usage: BUILD=before|after node probe78.mjs [tag]
import { FullHD, Label, Scenario, launch, loadAverage, startPreview, stopPreview } from './common.mjs';
const tag = process.argv[2] ?? 'p';
const preview = await startPreview();
const browser = await launch();
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(() => {
    const st = { marks: [], builds: { load: 0, warm: 0 }, pipes: 0 };
    window.__p78 = st;
    const now = () => +(performance.now() / 1000).toFixed(3);
    const watcher = setInterval(() => {
      const engine = window.__engine?.engine;
      if (!engine) return;
      clearInterval(watcher);
      const r = engine.renderer;
      const prev = r.debug.onNodeBuilderCreated;
      st.warmList = [];
      r.debug.onNodeBuilderCreated = (b, ro) => { if (r._precompilationState != null) { st.builds.warm++; const o = ro?.object; const path = []; for (let p = o; p && path.length < 3; p = p.parent) path.push(`${p.type}:${p.name || '-'}`); st.warmList.push(`${(performance.now()/1000).toFixed(2)} ${ro?.material?.type}:${ro?.material?.name || '-'} ${path.join('/')}`); } else st.builds.load++; prev?.(b, ro); };
      const mr = engine.markReady.bind(engine);
      engine.markReady = () => { st.marks.push(['markReady', now(), engine.frameIndex]); mr(); };
      const w = engine.warmup;
      if (w) {
        for (const name of ['compile', 'warmLoad', 'draw']) {
          const inner = w[name];
          if (typeof inner !== 'function') continue;
          w[name] = function (...a) {
            const t0 = performance.now();
            const out = inner.apply(this, a);
            if (name === 'compile' && a[0]?.isScene) st.marks.push(['compile-sync', now(), engine.frameIndex, +((performance.now() - t0) / 1000).toFixed(4)]);
            const label = name === 'compile' ? `${name}:${Array.isArray(a[0]) ? a[0].length : (a[0]?.isScene ? 'scene' : a[0]?.name || 'obj')}` : name;
            if (out && typeof out.then === 'function') out.then(() => { if (name !== 'compile' || label === 'compile:scene' || st.marks.length < 400) st.marks.push([label, now(), engine.frameIndex, +((performance.now() - t0) / 1000).toFixed(3), +(performance.now() - t0 > 0 ? 0 : 0)]); });
            else st.marks.push([label + ':sync', now(), engine.frameIndex, +((performance.now() - t0) / 1000).toFixed(3)]);
            return out;
          };
        }
      }
      void engine.ready.then(() => st.marks.push(['ready', now(), engine.frameIndex]));
    }, 2);
  });
  const url = new URL('/', preview.base);
  for (const [k, v] of Object.entries({ debug: '1', autostart: '1', scenario: Scenario })) url.searchParams.set(k, v);
  const load = loadAverage();
  await page.goto(url.href, { waitUntil: 'domcontentloaded', timeout: 180_000 });
  await page.waitForFunction(() => window.__p78?.marks.some((m) => m[0] === 'ready'), null, { timeout: 180_000, polling: 50 });
  const st = await page.evaluate(() => window.__p78);
  const mr = st.marks.find((m) => m[0] === 'markReady')?.[1] ?? 0;
  const key = st.marks.filter((m) => m[0] === 'markReady' || m[0] === 'ready' || ((m[0] === 'compile:scene' || m[0] === 'warmLoad') && m[1] >= mr - 1.5));
  const rounds = st.marks.filter((m) => m[0] === 'warmLoad').length;
  const zoneCompiles = st.marks.filter((m) => String(m[0]).startsWith('compile:') && m[0] !== 'compile:scene');
  console.log(`[${Label}/${tag}] load ${load} · ${key.map((m) => `${m[0]}@${m[1]}s f${m[2]}${m[3] !== undefined ? ` (${m[3]}s)` : ''}`).join(' · ')} · group compiles ${zoneCompiles.length}, max ${Math.max(0, ...zoneCompiles.map((m) => m[3]))}s · builds ${JSON.stringify(st.builds)} · errors ${errors.length} · rounds ${rounds} · ready-markReady ${(st.marks.find((m) => m[0] === 'ready')[1] - mr).toFixed(3)}s`);
  if (process.env.LIST) console.log(st.warmList.join('\n'));
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
}
