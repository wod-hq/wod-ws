// Frame budget per view of Stillwater Corrie and tier: CPU by system phase, GPU by pass, draws, triangles, GPU objects,
// heap. Also: first-visit live frames, load-phase long frames, and the cost of a live quality-tier switch.
// Usage: node views.mjs [medium,high]
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Measure, Scenario, jsHeap, launch, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const tiers = (process.argv[2] ?? 'medium,high').split(',');
const out = join(Measure, 'views');
await mkdir(out, { recursive: true });
const dt = 1 / 60;

// World coordinates (map originZ 1400: world z = 1400 - model z). Spawn from scenarios/stillwater-walk.json.
const Views = [
  { id: 'spawn', label: 'Spawn marker, Alder Ford (A) floor, spawn heading', at: [150, 1240], yaw: -0.6166 },
  { id: 'pocket-tarn', label: 'Tarn Basin (C) floor, looking across the basin to Quarry Notch', at: [640, 600], look: [468, 465] },
  { id: 'pocket-larch', label: 'Larch Shelf (E) floor (forest pocket), looking to Fir Gap', at: [850, 1070], look: [650, 1028] },
  { id: 'pass-throat', label: 'The Throat (pass A-B) midpoint, looking into Weir Hollow (B)', at: [262, 1082], look: [368, 942] },
  { id: 'sightline-crown', label: 'Crown Rocks above Kestrel Relay, 506 m sightline onto Generator Hall', at: [1078, 79], look: [1150, 580] },
];

function summarise(intervals) {
  const xs = intervals.map((i) => (typeof i === 'number' ? i : i.ms));
  if (!xs.length) return null;
  const s = [...xs].sort((a, b) => a - b);
  return {
    frames: xs.length,
    medianMs: s[Math.floor(s.length / 2)],
    p99Ms: s[Math.ceil(s.length * 0.99) - 1],
    maxMs: s.at(-1),
    over33: xs.filter((x) => x > 33.3).length,
    over50: xs.filter((x) => x > 50).length,
    droppedVsyncs: xs.reduce((n, x) => n + Math.max(0, Math.round(x / (1000 / 60)) - 1), 0),
  };
}

async function liveWindow(page, ms) {
  return page.evaluate(async (ms) => {
    const out = [];
    let last = null;
    const end = performance.now() + ms;
    while (performance.now() < end) {
      const t = await new Promise((r) => requestAnimationFrame(r));
      if (last !== null) out.push(t - last);
      last = t;
    }
    return out;
  }, ms);
}

async function tierSwitch(page, tier, ms) {
  return page.evaluate(async ({ tier, ms }) => {
    const b = window.__engine;
    const from = b.engine.quality;
    const t0 = performance.now();
    b.setQuality(tier);
    const callMs = performance.now() - t0;
    const intervals = [];
    let last = t0;
    while (performance.now() < t0 + ms) {
      const t = await new Promise((r) => requestAnimationFrame(r));
      intervals.push({ at: t - t0, ms: t - last });
      last = t;
    }
    const long = b.trace.longFrames().filter((f) => f.at >= t0).map((f) => ({ at: f.at - t0, intervalMs: f.intervalMs, frameMs: f.frameMs, renderMs: f.renderMs, phases: f.phases, gpu: f.gpu, spans: f.spans.slice(0, 8).map((s) => ({ kind: s.kind, label: s.label, ms: s.ms })), scripts: f.scripts }));
    return { from, to: tier, callMs, intervals, long };
  }, { tier, ms });
}

async function measureView(page, view) {
  // Place, settle the ground, colliders, scatter and zone streaming, live.
  const placed = await page.evaluate(async ({ view }) => {
    const g = window.__game, b = window.__engine, e = b.engine;
    const sys = e.systems;
    const zs = sys.find((s) => s.name === 'zone-streaming');
    b.resume();
    const t0 = performance.now();
    await g.teleport(view.at[0], view.at[1]);
    const p = g.systems.player.state;
    if (view.look) { const [x, z] = view.look; g.lookAt(x, g.systems.terrain.heightAt(x, z) + 4, z); }
    else { p.yaw = view.yaw; p.pitch = 0; }
    let settleError = null;
    try {
      await g.systems.terrain.settled(60_000);
      if (zs?.settled) await zs.settled(60_000);
    } catch (error) { settleError = String(error); }
    return { settleMs: performance.now() - t0, settleError };
  }, { view });
  await sleep(1500);
  const live = summarise(await liveWindow(page, 3000));
  const sample = await page.evaluate(async ({ dt }) => {
    const g = window.__game, b = window.__engine, e = b.engine, tr = b.trace;
    const sys = e.systems;
    const zs = sys.find((s) => s.name === 'zone-streaming');
    const rc = sys.find((s) => s.name === 'region-culling');
    b.step(60, dt);
    await b.gpuIdle();
    // 1) Untraced throughput, as perf/Perf.ts.
    tr.disable();
    let draws = 0, tris = 0;
    const start = performance.now();
    for (let i = 0; i < 120; i++) {
      e.frame(dt);
      draws += e.renderer.info.render.drawCalls;
      tris += e.renderer.info.render.triangles;
    }
    await b.gpuIdle();
    const msPerFrame = (performance.now() - start) / 120;
    const cpuMsSmoothed = b.stats().cpuMs;
    // 2) Serialized: CPU inside frame(), then wait for the GPU to finish that frame.
    const serial = [];
    for (let i = 0; i < 30; i++) {
      const a = performance.now();
      e.frame(dt);
      const c = performance.now();
      await b.gpuIdle();
      serial.push({ cpu: c - a, total: performance.now() - a });
    }
    // 3) Traced: every frame kept (longFrameMs 0), for the system phases.
    tr.enable({ longFrameMs: 0, keep: 400, console: false });
    tr.clear();
    for (let i = 0; i < 120; i++) e.frame(dt);
    await b.gpuIdle();
    const frames = tr.longFrames().slice(-120);
    tr.enable({ longFrameMs: 50, keep: 200, console: false });
    const phaseSum = new Map();
    let frameSum = 0, renderSum = 0;
    for (const f of frames) {
      frameSum += f.frameMs;
      renderSum += f.renderMs;
      for (const p of f.phases) phaseSum.set(p.name, (phaseSum.get(p.name) ?? 0) + p.ms);
    }
    const n = frames.length || 1;
    const phases = [...phaseSum].map(([name, ms]) => ({ name, ms: ms / n })).sort((a, b) => b.ms - a.ms);
    const traced = { frames: frames.length, frameMs: frameSum / n, renderMs: renderSum / n, phases, otherMs: frameSum / n - renderSum / n - phases.reduce((s, p) => s + p.ms, 0) };
    // 4) GPU per pass, timestamp queries (as perf/Perf.ts --profile).
    const gpuPasses = new Map();
    let timedFrames = 0;
    for (let i = 0; i < 6; i++) {
      const pending = e.requestGpuTiming();
      e.frame(dt);
      const f = await pending;
      if (!f) break;
      timedFrames++;
      for (const p of f.passes) gpuPasses.set(p.name, (gpuPasses.get(p.name) ?? 0) + p.ms);
    }
    const gpu = timedFrames === 0 ? null : {
      timedFrames,
      passSumMs: [...gpuPasses.values()].reduce((s, ms) => s + ms, 0) / timedFrames,
      passes: [...gpuPasses].map(([name, ms]) => ({ name, ms: ms / timedFrames })).sort((a, b) => b.ms - a.ms),
    };
    const info = e.renderer.info;
    const pipes = e.renderer._pipelines;
    const p = g.state();
    return {
      backend: e.backend,
      tier: e.quality,
      msPerFrame,
      cpuMsSmoothed,
      drawCalls: Math.round(draws / 120),
      triangles: Math.round(tris / 120),
      serial,
      traced,
      gpu,
      memory: { ...info.memory },
      pipelines: pipes ? { cached: pipes.caches.size, vertexPrograms: pipes.programs.vertex.size, fragmentPrograms: pipes.programs.fragment.size, computePrograms: pipes.programs.compute.size } : null,
      region: rc?.current?.id ?? null,
      stream: zs?.stats?.() ?? null,
      position: p.position,
      yaw: p.yaw,
      pitch: p.pitch,
      camera: e.camera.position.toArray(),
      pixelRatio: e.renderer.getPixelRatio(),
      drawingBuffer: [e.canvas.width, e.canvas.height],
    };
  }, { dt });
  const heap = await jsHeap(page);
  await page.evaluate(() => window.__engine.resume());
  await sleep(500);
  await page.screenshot({ path: join(out, `${sample.tier}-${view.id}.png`) });
  const serialSorted = (k) => sample.serial.map((s) => s[k]).sort((a, b) => a - b);
  const sc = serialSorted('cpu'), st = serialSorted('total');
  return {
    view: view.id, label: view.label, ...placed, live, ...sample,
    serialMedian: { cpuMs: sc[Math.floor(sc.length / 2)], cpuPlusGpuWaitMs: st[Math.floor(st.length / 2)] },
    jsHeapUsedMB: heap.used / 1048576, jsHeapTotalMB: heap.total / 1048576,
  };
}

const preview = await startPreview();
console.log(`preview on ${preview.base}`);
const browser = await launch();
const runs = [];
try {
  const adapter = await (async () => {
    const page = await browser.newPage();
    await page.goto(new URL('perf-probe.html', preview.base).href);
    const a = await page.evaluate(async () => {
      const ad = await navigator.gpu?.requestAdapter({ powerPreference: 'high-performance' });
      if (!ad) return null;
      return { description: ad.info?.description, vendor: ad.info?.vendor, architecture: ad.info?.architecture, timestampQuery: ad.features.has('timestamp-query') };
    });
    await page.close();
    return a;
  })();
  console.log('adapter', JSON.stringify(adapter), 'chrome', browser.version());
  if (!adapter) throw new Error('WebGPU adapter is null');
  for (const [index, tier] of tiers.entries()) {
    const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
    const page = await context.newPage();
    const consoleLines = [];
    const errors = [];
    page.on('console', (m) => consoleLines.push(`${m.type()}: ${m.text().slice(0, 2000)}`));
    page.on('pageerror', (e) => errors.push(e.message));
    console.log(`[${tier}] opening ${Scenario}`);
    const readySeconds = await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario, trace: '1' });
    const startTier = await page.evaluate(() => window.__engine.engine.quality);
    const firstLive = await liveWindow(page, 10_000);
    const load = await page.evaluate(() => ({ report: window.__engine.trace.report(), longFrames: window.__engine.trace.longFrames() }));
    const switchToTier = startTier === tier ? null : await tierSwitch(page, tier, 8000);
    const views = [];
    for (const view of Views) {
      console.log(`[${tier}] view ${view.id}`);
      const v = await measureView(page, view);
      console.log(`  cpu ${v.traced.frameMs.toFixed(2)} ms traced / ${v.msPerFrame.toFixed(2)} ms per frame pipelined / serial cpu+gpu ${v.serialMedian.cpuPlusGpuWaitMs.toFixed(2)} ms · draws ${v.drawCalls} · tris ${v.triangles} · region ${v.region}`);
      views.push(v);
    }
    const other = tier === 'high' ? 'medium' : 'high';
    const switchAway = await tierSwitch(page, other, 8000);
    const switchBack = await tierSwitch(page, tier, 8000);
    const run = {
      tier, contextIndex: index, cacheState: index === 0 ? 'cold (first context of a fresh browser profile)' : 'warm (same browser, earlier context loaded the scenario)',
      readySeconds, startTier, firstLive: { summary: summarise(firstLive), intervals: firstLive }, load,
      switches: [switchToTier, switchAway, switchBack].filter(Boolean).map((s) => ({ ...s, summary: summarise(s.intervals) })),
      views, errors,
    };
    runs.push(run);
    await writeFile(join(out, `views-${tier}.json`), JSON.stringify(run, null, 1));
    await writeFile(join(out, `console-${tier}.log`), consoleLines.join('\n'));
    await context.close();
  }
  await writeFile(join(out, 'device.json'), JSON.stringify({ adapter, chrome: browser.version() }, null, 1));
} finally {
  await browser.close();
  await stopPreview(preview);
}
console.log('done');
