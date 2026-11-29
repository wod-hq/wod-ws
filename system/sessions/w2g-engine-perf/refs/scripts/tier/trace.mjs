// Tier switches at 1512x982 DPR 2 on Stillwater's spawn, as i80 switch.mjs, plus what each node build was for (object
// and material names) and pipelines from the bridge's `compiles()`. PROBE=1 adds &autoQualitySample=1.
// Usage: I76_BUILD=<dir> node trace.mjs <out.json>
import { writeFile } from 'node:fs/promises';
import { Scenario, launch, loadAverage, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const outFile = process.argv[2];
const probe = process.env.PROBE === '1';
const order = ['medium', 'high', 'ultra', 'high', 'medium', 'high', 'ultra', 'high', 'medium', 'high', 'ultra', 'high', 'low', 'high', 'low', 'high'];
const loadBefore = loadAverage();
const preview = await startPreview();
const browser = await launch();
try {
  const page = await (await browser.newContext({ viewport: { width: 1512, height: 982 }, deviceScaleFactor: 2 })).newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  const params = { debug: '1', autostart: '1', scenario: Scenario };
  if (probe) params.autoQualitySample = '1';
  const readySeconds = await navigate(page, preview.base, params);
  await page.evaluate(async () => {
    const g = window.__game, b = window.__engine, e = b.engine;
    await g.teleport(150, 1240);
    const p = g.systems.player.state; p.yaw = -0.6166; p.pitch = 0;
    await g.systems.terrain.settled(60_000);
    await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
    const state = { builds: 0, names: [] };
    const previous = e.renderer.debug.onNodeBuilderCreated;
    e.renderer.debug.onNodeBuilderCreated = (builder, ro) => {
      state.builds++;
      const o = ro?.object ?? builder?.object, m = ro?.material ?? builder?.material;
      let path = o?.name || o?.type || '?';
      for (let q = o?.parent, n = 0; q && n < 3; q = q.parent, n++) path = `${q.name || q.type}/${path}`;
      state.names.push(`${path} | ${m?.name || m?.type || '?'} | ${ro?.context?.shadowMap === undefined ? '' : ''}${ro?.camera?.isOrthographicCamera ? 'ortho' : ''}`);
      if (previous) previous(builder, ro);
    };
    window.__builds = state;
  });
  await sleep(3000);
  const start = await page.evaluate(() => ({ tier: window.__engine.engine.quality, compiles: window.__engine.compiles() }));
  const switches = [];
  for (const tier of order) {
    const row = await page.evaluate(async (tier) => {
      const b = window.__engine, e = b.engine;
      const from = e.quality;
      const c0 = JSON.stringify(b.compiles());
      const builds0 = window.__builds.builds;
      window.__builds.names = [];
      const t0 = performance.now();
      b.setQuality(tier);
      const callMs = performance.now() - t0;
      const iv = [];
      let last = t0;
      while (performance.now() < t0 + 2500) {
        const t = await new Promise((r) => requestAnimationFrame(r));
        iv.push(+(t - last).toFixed(1));
        last = t;
      }
      const stall = iv.reduce((s, x) => s + Math.max(0, x - 16.7), 0);
      return { from, to: tier, callMs: +callMs.toFixed(1), firstMs: iv[0], maxMs: Math.max(...iv), stallMs: +stall.toFixed(1),
        over33: iv.filter((x) => x > 33.4).length, builds: window.__builds.builds - builds0, names: window.__builds.names.slice(0, 20),
        compilesBefore: JSON.parse(c0), compilesAfter: b.compiles(), head: iv.slice(0, 6) };
    }, tier);
    const pip = JSON.stringify(row.compilesAfter) === JSON.stringify(row.compilesBefore) ? 'same' : `${JSON.stringify(row.compilesBefore)} -> ${JSON.stringify(row.compilesAfter)}`;
    console.log(`${row.from}->${row.to} first ${row.firstMs} max ${row.maxMs} stall ${row.stallMs} builds ${row.builds} compiles ${pip} head ${row.head.join(',')}`);
    for (const n of row.names) console.log(`    ${n}`);
    switches.push(row);
    await sleep(1500);
  }
  await writeFile(outFile, JSON.stringify({ build: process.env.I76_BUILD, probe, readySeconds, loadBefore, loadAfter: loadAverage(), start, switches, errors }, null, 1));
  console.log(`ready ${readySeconds.toFixed(2)} s; load ${loadBefore} -> ${loadAverage()}; errors ${errors.length} ${errors.slice(0, 3).join(' | ')}`);
} finally {
  await browser.close();
  await stopPreview(preview);
}
