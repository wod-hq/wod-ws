// Iteration 79 walk: walk78.mjs (90 s of Stillwater's A2 route at high, 1920x1080, node builds and pipelines counted
// from page start) plus main-thread long tasks (`longtask` and `long-animation-frame` with script attribution) and
// per-frame engine system times, so each task over 50 ms gets a source; `--room` walks in a room on a local room server.
// Usage: BUILD=before|after node walk79.mjs [tag] [--room] [--seconds 90]
import { spawn, execSync } from 'node:child_process';
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Label, Out, Scenario, WebRoot, launch, loadAverage, sleep, startPreview, stopPreview } from './common.mjs';

const argv = process.argv.slice(2);
const secIndex = argv.indexOf('--seconds');
const seconds = secIndex >= 0 ? Number(argv[secIndex + 1]) : 90;
const inRoom = argv.includes('--room');
const profiling = argv.includes('--profile');
const tag = argv.find((a, i) => !a.startsWith('--') && (secIndex < 0 || i !== secIndex + 1)) ?? 'w1';
const Route = [[200, 1168], [250, 1100], [280, 1060], [310, 1030], [340, 990], [368, 942], [450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070]];
const RoomRoot = join(WebRoot, '../room-server');

async function startRoom() {
  const port = 20000 + Math.floor(Math.random() * 20000);
  const child = spawn(join(RoomRoot, 'node_modules/.bin/tsx'), ['src/main.ts'], {
    cwd: RoomRoot, detached: true, stdio: ['ignore', 'pipe', 'pipe'],
    env: { ...process.env, PORT: String(port), HOST: '127.0.0.1', SCENARIO: Scenario, TICKETLESS: 'allow', WHITEOUT_PROP_HISTORY: join(Out, 'room-props'), ROOM_HISTORY: '600' },
  });
  let log = '';
  child.stdout.on('data', (c) => (log += c)); child.stderr.on('data', (c) => (log += c));
  const url = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 480; i++) {
    if (await fetch(`${url}/health`).then((r) => r.json()).then((h) => h.ok === true, () => false)) return { child, port, url };
    await sleep(250);
  }
  throw new Error(`room server did not start: ${log.slice(-1500)}`);
}
async function stopRoom(room) {
  try { process.kill(-room.child.pid, 'SIGINT'); } catch {}
  await sleep(1200);
  try { process.kill(-room.child.pid, 'SIGKILL'); } catch {}
  try { execSync(`lsof -ti tcp:${room.port} -sTCP:LISTEN | xargs kill`, { stdio: 'ignore' }); } catch {}
}

const room = inRoom ? await startRoom() : null;
if (room) process.env.ROOM_SERVER = room.url;
const preview = await startPreview();
const browser = await launch();
const load = { start: loadAverage() };
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const cdp = profiling ? await context.newCDPSession(page) : null;
  if (cdp) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 }); await cdp.send('Profiler.start'); }
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 300)); });
  await page.addInitScript(() => {
    const st = { readyAt: null, readyFrame: null, counts: { before: {}, after: {} }, events: [], walk: null, walkAt: null, walkEnd: null, tasks: [], loafs: [], frames: [] };
    window.__w79 = st;
    let renderer = null;
    const frame = () => window.__engine?.engine.frameIndex ?? -1;
    const record = (kind, extra) => {
      const after = st.readyAt !== null;
      const warm = renderer?._precompilationState != null;
      const key = `${kind}${warm ? ':warm' : ''}`;
      const bucket = after ? st.counts.after : st.counts.before;
      bucket[key] = (bucket[key] ?? 0) + 1;
      if (st.walk) st.walk[key] = (st.walk[key] ?? 0) + 1;
      if (after && st.events.length < 200) st.events.push({ t: +(performance.now() - st.readyAt).toFixed(0), frame: frame(), walk: !!st.walk, kind, warm, ...extra() });
    };
    for (const [name, kind] of [['createRenderPipeline', 'pipe'], ['createComputePipeline', 'cpipe']]) {
      const inner = GPUDevice.prototype[name];
      GPUDevice.prototype[name] = function (d) { record(kind, () => ({ label: d?.label ?? '' })); return inner.apply(this, arguments); };
    }
    new PerformanceObserver((list) => { for (const e of list.getEntries()) st.tasks.push({ start: +e.startTime.toFixed(1), ms: +e.duration.toFixed(1) }); }).observe({ type: 'longtask', buffered: true });
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        if (e.duration < 50) continue;
        st.loafs.push({ start: +e.startTime.toFixed(1), ms: +e.duration.toFixed(1), render: +(e.renderStart ? e.startTime + e.duration - e.renderStart : 0).toFixed(1),
          scripts: e.scripts.filter((s) => s.duration >= 5).sort((a, b) => b.duration - a.duration).slice(0, 4).map((s) => `${s.invoker || s.invokerType}${s.sourceFunctionName ? ` ${s.sourceFunctionName}` : ''} ${s.duration.toFixed(0)}`) });
      }
    }).observe({ type: 'long-animation-frame', buffered: true });
    // Per-frame system times: every system method wrapped once; a frame over 30 ms keeps its top three.
    const acc = new Map();
    const wrap = (system) => {
      if (system.__w79) return; system.__w79 = true;
      for (const m of ['preUpdate', 'fixedUpdate', 'update', 'lateUpdate']) {
        const f = system[m]; if (typeof f !== 'function') continue;
        system[m] = function () { const t = performance.now(); try { return f.apply(this, arguments); } finally { const k = system.name ?? '?'; acc.set(k, (acc.get(k) ?? 0) + performance.now() - t); } };
      }
    };
    const watcher = setInterval(() => {
      const engine = window.__engine?.engine;
      if (!engine) return;
      if (!renderer) {
        renderer = engine.renderer;
        renderer.debug.onNodeBuilderCreated = (builder, ro) => record(ro?.isComputeNode ? 'cnode' : 'node', () => ({ mat: ro?.material ? `${ro.material.type}:${ro.material.name || '-'}` : '?', obj: ro?.object?.name ?? '' }));
        void engine.ready.then(() => { st.readyAt = performance.now(); st.readyFrame = engine.frameIndex; });
        const render = renderer.render;
        renderer.render = function () { const t = performance.now(); try { return render.apply(this, arguments); } finally { acc.set('render', (acc.get('render') ?? 0) + performance.now() - t); } };
        const frameFn = engine.frame;
        engine.frame = function () {
          acc.clear(); const t = performance.now();
          try { return frameFn.apply(this, arguments); } finally {
            const ms = performance.now() - t;
            if (ms > 30 && st.frames.length < 2000) st.frames.push({ start: +t.toFixed(1), ms: +ms.toFixed(1), frame: engine.frameIndex, top: [...acc].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => `${k} ${v.toFixed(0)}`) });
          }
        };
      }
      for (const s of engine.systems) wrap(s);
    }, 20);
  });
  const url = new URL('/', preview.base);
  for (const [k, v] of Object.entries({ debug: '1', autostart: '1', scenario: Scenario, trace: '1', ...(room ? { room: `w79-${Date.now().toString(36)}`, name: 'Walk' } : {}) })) url.searchParams.set(k, v);
  await page.goto(url.href, { waitUntil: 'domcontentloaded', timeout: 180_000 });
  await page.waitForFunction(() => window.__w79?.readyAt !== null, null, { timeout: 180_000, polling: 20 });
  const readySeconds = await page.evaluate(() => window.__w79.readyAt / 1000);
  let profiled = null;
  if (cdp) {
    await sleep(2000);
    const { profile } = await cdp.send('Profiler.stop');
    const tasks = await page.evaluate(() => window.__w79.tasks.map((t) => [t.start, t.ms]));
    profiled = analyse(profile, tasks);
  }
  // Play starts when the loading screen hands over (phase leaves Loading): the time the player waits.
  await page.evaluate(() => { const b = window.__engine; if (b.engine.quality !== 'high') b.setQuality('high'); });
  await page.evaluate(async () => {
    const g = window.__game, e = window.__engine.engine;
    await g.systems.terrain.settled(60_000);
    await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
  });
  await sleep(3000);
  const settledAfterReady = await page.evaluate(() => ({ ...window.__w79.counts.after }));
  // A light toggled in a room: the zone's own light of a placement goes off and on through `applyPropState`, as a room's
  // prop state would; node builds and pipelines over the 60 frames after count.
  const toggle = inRoom ? await page.evaluate(async () => {
    const z = window.__game.game.zone, st = window.__w79;
    const count = () => Object.values(st.counts.after).reduce((a, b) => a + b, 0);
    const frames = (n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); });
    const light = z.lights.find((l) => l.userData.iid !== undefined && l.intensity > 0) ?? z.lights.find((l) => l.userData.iid !== undefined);
    if (!light) return { skipped: 'no bound light', lights: z.lights.length };
    const iid = light.userData.iid, c0 = count(), on0 = light.intensity;
    z.applyPropState(iid, { pid: 0, pose: null, open: null, gone: false, parts: [], unlit: true }, { immediate: true });
    await frames(30);
    const off = light.intensity, visibleOff = light.visible;
    z.applyPropState(iid, null, { immediate: true });
    await frames(30);
    return { iid, on0, off, on: light.intensity, visibleOff, builds: count() - c0, lights: z.lights.length };
  }) : null;
  load.walkStart = loadAverage();
  const walk = await page.evaluate(async ({ seconds, route }) => {
    const g = window.__game, e = window.__engine.engine;
    const p = g.game.player.state;
    const st = window.__w79;
    st.walk = {}; st.walkAt = performance.now();
    const t0 = performance.now();
    g.input.inject('move', { x: 0, y: 1 });
    const log = [];
    let wp = 0;
    while (performance.now() - t0 < seconds * 1000) {
      const t = await new Promise((r) => requestAnimationFrame(r));
      const pos = p.position;
      while (wp < route.length && Math.hypot(route[wp][0] - pos.x, route[wp][1] - pos.z) < 6) wp++;
      if (wp < route.length) { const [x, z] = route[wp]; p.yaw = Math.atan2(-(x - pos.x), -(z - pos.z)); } else g.input.inject('move', null);
      log.push([t - t0, e.frameIndex]);
    }
    g.input.inject('move', null);
    const counts = st.walk; st.walk = null; st.walkEnd = performance.now();
    const spikes = [];
    for (let i = 1; i < log.length; i++) { const gap = log[i][0] - log[i - 1][0]; if (gap >= 50) spikes.push({ at: +log[i][0].toFixed(0), ms: +gap.toFixed(1) }); }
    const iv = log.slice(1).map((r, i) => r[0] - log[i][0]).sort((a, b) => a - b);
    return { frames: log.length, wpReached: wp, counts, spikes50: spikes.length, over33: iv.filter((x) => x > 33.3).length, median: iv[Math.floor(iv.length / 2)], max: iv.at(-1), spikes };
  }, { seconds, route: Route });
  load.end = loadAverage();
  const final = await page.evaluate(() => {
    const st = window.__w79;
    const source = (task) => {
      const end = task.start + task.ms;
      const fr = st.frames.filter((f) => f.start >= task.start - 1 && f.start <= end).sort((a, b) => b.ms - a.ms)[0];
      const lf = st.loafs.filter((l) => l.start <= task.start + 1 && l.start + l.ms >= end - 1).sort((a, b) => b.ms - a.ms)[0];
      return { ...task, phase: task.start < st.readyAt ? 'load' : task.start < st.walkAt ? 'settle' : task.start <= st.walkEnd ? 'walk' : 'end', frame: fr ? `frame ${fr.ms}: ${fr.top.join(', ')}` : null, scripts: lf?.scripts ?? null };
    };
    const tasks = st.tasks.map(source).sort((a, b) => b.ms - a.ms);
    const by = (phase) => tasks.filter((t) => t.phase === phase);
    const sum = (list) => ({ over50: list.length, over100: list.filter((t) => t.ms > 100).length, max: list[0]?.ms ?? 0, top: list.slice(0, 6) });
    return { after: st.counts.after, before: st.counts.before, events: st.events.slice(0, 60), bridge: typeof window.__engine.compiles === 'function' ? window.__engine.compiles() : null,
      phases: { load: sum(by('load')), settle: sum(by('settle')), walk: sum(by('walk')) } };
  });
  const result = { build: Label, tag, room: inRoom, readySeconds, toggle, profiled, load, errors: errors.slice(0, 20), settledAfterReady, ...walk, ...final };
  await writeFile(join(Out, `walkroom-${Label}-${tag}.json`), JSON.stringify(result, null, 1));
  const fmt = (o) => Object.entries(o ?? {}).map(([k, v]) => `${k} ${v}`).join(', ') || 'none';
  const ph = (p) => `${p.over50}/${p.over100} max ${p.max} [${p.top[0] ? (p.top[0].frame ?? p.top[0].scripts?.join('; ') ?? '?') : '-'}]`;
  console.log(`[${Label}/${tag}${inRoom ? '/room' : ''}] ready ${readySeconds.toFixed(2)} s · tasks>50/>100 load ${ph(final.phases.load)} · settle ${ph(final.phases.settle)} · walk ${ph(final.phases.walk)} · after ready: ${fmt(final.after)} · walk builds: ${fmt(walk.counts)} · spikes>=50 ${walk.spikes50} · max ${walk.max?.toFixed(1)} · wp ${walk.wpReached}/${Route.length} · load ${load.start} | ${load.end} · toggle ${JSON.stringify(toggle)} · errors ${errors.length}`);
  for (const o of profiled ?? []) console.log(`  profiled ${o.ms} ms at ${o.start}: self ${o.self.slice(0, 4).join('; ')} · incl ${o.inclusive.slice(0, 12).join('; ')}`);
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
  if (room) await stopRoom(room);
}

function analyse(profile, tasks) {
  const nodes = new Map(profile.nodes.map((n) => [n.id, n]));
  const parent = new Map();
  for (const n of profile.nodes) for (const c of n.children ?? []) parent.set(c, n.id);
  const name = (n) => `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').pop()}:${n.callFrame.lineNumber + 1}`;
  let t = profile.startTime;
  const samples = profile.samples.map((id, i) => { t += profile.timeDeltas[i]; return [t, id]; });
  const longest = tasks.reduce((a, b) => (b[1] > a[1] ? b : a), [0, 0]);
  const busy = samples.filter(([, id]) => !['(idle)', '(program)', '(garbage collector)'].includes(nodes.get(id).callFrame.functionName));
  let best = { offset: 0, hits: -1 };
  const t0 = profile.startTime;
  for (let off = -2000; off <= 8000; off += 5) {
    const a = t0 + (longest[0] + off) * 1000, b = a + longest[1] * 1000;
    let hits = 0; for (const [ts] of busy) if (ts >= a && ts <= b) hits++;
    if (hits > best.hits) best = { offset: off, hits };
  }
  const out = [];
  for (const [start, ms] of tasks.filter(([, ms]) => ms > 100)) {
    const a = t0 + (start + best.offset) * 1000, b = a + ms * 1000;
    const self = new Map(), incl = new Map();
    for (const [ts, id] of samples) {
      if (ts < a || ts > b) continue;
      const k = name(nodes.get(id));
      self.set(k, (self.get(k) ?? 0) + 1);
      const seen = new Set();
      for (let p = id; p !== undefined; p = parent.get(p)) { const kk = name(nodes.get(p)); if (seen.has(kk)) continue; seen.add(kk); incl.set(kk, (incl.get(kk) ?? 0) + 1); }
    }
    const top = (m, n) => [...m].sort((x, y) => y[1] - x[1]).slice(0, n).map(([k, v]) => `${k} ${(v * 0.2).toFixed(0)}ms`);
    out.push({ start: +start.toFixed(0), ms: +ms.toFixed(0), self: top(self, 6), inclusive: top(incl, 30).filter((x) => !x.startsWith('(root)') && !x.startsWith('(program)')) });
  }
  return out;
}
