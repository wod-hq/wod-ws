// Load probe: opens the game (solo, or a room with --room), records long tasks with LoAF script attribution, the
// AudioContext constructor's time and start, and each sound's render ms from the audio bridge. No CPU profiler.
// check-78-80 copy: every load task and LoAF of 100 ms or more is kept (the original kept the top 6). Usage: BUILD=after [SCENARIO_ID=..] node probe.mjs <tag> [--room]
import { spawn, execSync } from 'node:child_process';
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Label, Out, Scenario, WebRoot, launch, loadAverage, sleep, startPreview, stopPreview } from './common.mjs';
const argv = process.argv.slice(2);
const inRoom = argv.includes('--room');
const tag = argv.find((a) => !a.startsWith('--')) ?? 'p1';
const RoomRoot = join(WebRoot, '../room-server');
async function startRoom() {
  const port = 20000 + Math.floor(Math.random() * 20000);
  const child = spawn(join(RoomRoot, 'node_modules/.bin/tsx'), ['src/main.ts'], { cwd: RoomRoot, detached: true, stdio: 'ignore',
    env: { ...process.env, PORT: String(port), HOST: '127.0.0.1', SCENARIO: Scenario, TICKETLESS: 'allow', WHITEOUT_PROP_HISTORY: join(Out, 'room-props'), ROOM_HISTORY: '600' } });
  const url = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 480; i++) { if (await fetch(`${url}/health`).then((r) => r.json()).then((h) => h.ok === true, () => false)) return { child, port, url }; await sleep(250); }
  throw new Error('room server did not start');
}
const room = inRoom ? await startRoom() : null;
if (room) process.env.ROOM_SERVER = room.url;
const preview = await startPreview();
const browser = await launch();
const load = loadAverage();
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await page.addInitScript(() => {
    const st = { tasks: [], loafs: [], ctx: [], readyAt: null };
    window.__probe = st;
    new PerformanceObserver((l) => { for (const e of l.getEntries()) st.tasks.push([+e.startTime.toFixed(0), +e.duration.toFixed(0)]); }).observe({ type: 'longtask', buffered: true });
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration >= 50) st.loafs.push({ start: +e.startTime.toFixed(0), ms: +e.duration.toFixed(0),
      scripts: e.scripts.filter((s) => s.duration >= 5).map((s) => `${s.invoker} ${s.sourceFunctionName || '-'} @${s.startTime.toFixed(0)} ${s.duration.toFixed(0)}`) }); }).observe({ type: 'long-animation-frame', buffered: true });
    const Native = window.AudioContext;
    window.AudioContext = class extends Native { constructor(...a) { const t = performance.now(); super(...a); st.ctx.push([+t.toFixed(0), +(performance.now() - t).toFixed(1)]); } };
    const w = setInterval(() => { const e = window.__engine?.engine; if (!e) return; clearInterval(w); void e.ready.then(() => { st.readyAt = performance.now(); }); }, 10);
  });
  const url = new URL('/', preview.base);
  for (const [k, v] of Object.entries({ debug: '1', autostart: '1', scenario: Scenario, ...(room ? { room: `p-${Date.now().toString(36)}`, name: 'Probe' } : {}) })) url.searchParams.set(k, v);
  await page.goto(url.href, { waitUntil: 'domcontentloaded', timeout: 180_000 });
  await page.waitForFunction(() => window.__probe?.readyAt !== null, null, { timeout: 180_000, polling: 50 });
  await sleep(3000);
  const r = await page.evaluate(() => {
    const st = window.__probe;
    const sounds = window.__audio ? window.__audio.sounds().slice().sort((a, b) => b.ms - a.ms).slice(0, 4).map((s) => `${s.id} ${s.ms?.toFixed(0)}`) : null;
    const renderMs = window.__audio?.inspect().renderMs;
    return { readyAt: st.readyAt, tasks: st.tasks.filter(([s]) => s < st.readyAt).sort((a, b) => b[1] - a[1]).filter(([, ms], i) => i < 6 || ms >= 100), loafs: st.loafs.filter((l) => l.start < st.readyAt).sort((a, b) => b.ms - a.ms).filter((l, i) => i < 6 || l.ms >= 100), ctx: st.ctx, sounds, renderMs };
  });
  await writeFile(join(Out, `probe-${Label}-${tag}.json`), JSON.stringify({ load, ...r }, null, 1));
  console.log(`[probe ${Label}/${tag}${inRoom ? '/room' : ''}] ready ${(r.readyAt / 1000).toFixed(2)} s · load ${load} · ctx ${JSON.stringify(r.ctx)} · sounds ${JSON.stringify(r.sounds)} renderMs ${r.renderMs}`);
  console.log('  tasks', JSON.stringify(r.tasks));
  for (const l of r.loafs) console.log(`  loaf ${l.ms} @${l.start}: ${l.scripts.join(' | ')}`);
} finally {
  await browser.close();
  await stopPreview(preview);
  if (room) { try { process.kill(-room.child.pid, 'SIGINT'); } catch {} await sleep(1000); try { process.kill(-room.child.pid, 'SIGKILL'); } catch {} try { execSync(`lsof -ti tcp:${room.port} -sTCP:LISTEN | xargs kill`, { stdio: 'ignore' }); } catch {} }
}
