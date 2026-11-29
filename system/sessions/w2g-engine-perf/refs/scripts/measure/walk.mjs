// Live walks across Stillwater Corrie (Alder Ford -> The Throat -> Weir Hollow -> Outlet Falls -> Tarn Basin) with the
// engine trace (?trace=1, long frames over 33.3 ms) and, optionally, a Chrome trace over CDP from before navigation.
// Usage: node walk.mjs label:tier:cdp|nocdp[:room] ... [--seconds 90]
// Runs share one browser (the first is a cold profile). Room runs start the room server on Stillwater.
import { spawn, execSync } from 'node:child_process';
import { createWriteStream } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import net from 'node:net';
import { join } from 'node:path';
import { FullHD, Measure, RoomServerRoot, Scenario, jsHeap, launch, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const argv = process.argv.slice(2);
const secIndex = argv.indexOf('--seconds');
const seconds = secIndex >= 0 ? Number(argv[secIndex + 1]) : 90;
const out = join(Measure, 'walks');
await mkdir(out, { recursive: true });

// Routes found walkable by probe.mjs (stepped, 90 s, no stuck). The spawn route through The Throat stuck at (297, 1037).
const Routes = {
  // Weir Hollow (B) -> Fir Gap (pass-x3) -> Larch Shelf (E, forest) -> Moraine Gap (pass-x4) -> Tarn Basin (C).
  BE: { start: [368, 942], wps: [[450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070], [772, 930], [728, 838], [690, 750], [640, 600]] },
  // Tarn Basin (C) -> Pipe Cut (pass-x6) -> Plant Hollow (P) -> Burnt Saddle (pass-x7) -> Larch Shelf (E).
  CP: { start: [600, 575], wps: [[700, 568], [800, 566], [872, 564], [912, 574], [950, 582], [1030, 595], [1112, 608], [1100, 700], [1090, 760], [1058, 860], [1012, 982], [930, 1030], [850, 1070]] },
  // From the spawn, no teleport (works in a room): Alder Ford (A) -> The Throat (pass-x1, east line) -> Weir Hollow (B)
  // -> no region (everything draws) -> Fir Gap (pass-x3) -> towards Larch Shelf (E).
  A2: { start: null, wps: [[200, 1168], [250, 1100], [280, 1060], [310, 1030], [340, 990], [368, 942], [450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070]] },
  // Spawn in Alder Ford (A) -> The Throat (pass-x1) -> Weir Hollow (B): stuck at (297, 1037) in a live walk.
  A: { start: null, wps: [[200, 1168], [262, 1082], [322, 1002], [368, 942], [398, 880], [432, 788], [470, 688], [560, 610], [640, 560], [760, 520]] },
};

const specs = argv.filter((a, i) => !a.startsWith('--') && (secIndex < 0 || i !== secIndex + 1)).map((s) => {
  const [label, tier, cdp, route, room] = s.split(':');
  if (!Routes[route]) throw new Error(`unknown route ${route}`);
  return { label, tier, cdp: cdp === 'cdp' || cdp === 'cdpwalk', cdpFrom: cdp === 'cdpwalk' ? 'walk' : 'nav', route, room: room === 'room' };
});

const Categories = [
  // The brief's list.
  'devtools.timeline', 'v8.gc', 'disabled-by-default-devtools.timeline.frame', 'disabled-by-default-v8.compile', 'gpu',
  // Added: tasks (RunTask), JS samples for top functions, user timing, V8 execution, Dawn (WebGPU) pipeline and shader
  // work in the GPU process. (toplevel and disabled-by-default-gpu.dawn were dropped after a trial: 245 MB per 40 s.)
  'disabled-by-default-devtools.timeline', 'disabled-by-default-v8.cpu_profiler', 'v8.execute',
  'blink.user_timing', 'gpu.dawn',
];

function freePort() {
  return new Promise((ok, fail) => {
    const probe = net.createServer();
    probe.on('error', fail);
    probe.listen(0, '127.0.0.1', () => {
      const { port } = probe.address();
      probe.close(() => ok(port));
    });
  });
}

async function startRoomServer() {
  const port = await freePort();
  const propDir = join(Measure, 'room-server-props');
  const child = spawn(join(RoomServerRoot, 'node_modules/.bin/tsx'), ['src/main.ts'], {
    cwd: RoomServerRoot,
    env: { ...process.env, PORT: String(port), SCENARIO: Scenario, TICKETLESS: 'allow', WHITEOUT_PROP_HISTORY: propDir, ROOM_HISTORY: '600' },
    stdio: ['ignore', 'pipe', 'pipe'],
    detached: true,
  });
  let log = '';
  child.stdout.on('data', (d) => (log += d));
  child.stderr.on('data', (d) => (log += d));
  const deadline = Date.now() + 120_000;
  for (;;) {
    const ok = await fetch(`http://127.0.0.1:${port}/health`).then((r) => r.json()).then((h) => h.ok).catch(() => false);
    if (ok) break;
    if (Date.now() > deadline || child.exitCode !== null) throw new Error(`room server did not start:\n${log}`);
    await sleep(250);
  }
  return { child, port, log: () => log };
}

function stopRoomServer(room) {
  try { process.kill(-room.child.pid, 'SIGINT'); } catch {}
  return sleep(1500).then(() => {
    try { process.kill(-room.child.pid, 'SIGKILL'); } catch {}
    try { execSync(`lsof -ti tcp:${room.port} | xargs kill`, { stdio: 'ignore' }); } catch {}
  });
}

async function startTracing(browser, file) {
  const cdp = await browser.newBrowserCDPSession();
  const stream = createWriteStream(file);
  stream.write('[\n');
  let first = true;
  let events = 0;
  cdp.on('Tracing.dataCollected', ({ value }) => {
    for (const ev of value) {
      stream.write((first ? '' : ',\n') + JSON.stringify(ev));
      first = false;
      events++;
    }
  });
  const complete = new Promise((resolve) => cdp.once('Tracing.tracingComplete', resolve));
  await cdp.send('Tracing.start', {
    transferMode: 'ReportEvents',
    traceConfig: { recordMode: 'recordAsMuchAsPossible', traceBufferSizeInKb: 1_800_000, includedCategories: Categories },
  });
  return async () => {
    await cdp.send('Tracing.end');
    const done = await complete;
    await new Promise((r) => stream.end('\n]\n', r));
    await cdp.detach();
    return { events, dataLossOccurred: done.dataLossOccurred ?? null };
  };
}

async function runOne(browser, base, spec, room) {
  const tag = spec.label;
  console.log(`[${tag}] ${spec.tier} ${spec.cdp ? 'with' : 'without'} CDP trace${spec.room ? ', in a room' : ''}`);
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const consoleLines = [];
  const errors = [];
  page.on('console', (m) => consoleLines.push(`${m.type()}: ${m.text().slice(0, 3000)}`));
  page.on('pageerror', (e) => errors.push(e.message));
  const traceFile = join(out, `${tag}.trace.json`);
  let stopTracing = spec.cdp && spec.cdpFrom === 'nav' ? await startTracing(browser, traceFile) : null;
  const navStart = Date.now();
  const params = { debug: '1', autostart: '1', scenario: Scenario, trace: '1' };
  let roomId = null;
  if (spec.room) { roomId = `measure-${Date.now().toString(36)}`; Object.assign(params, { room: roomId, name: 'Alpha' }); }
  await page.evaluate(() => console.timeStamp('nav-start')).catch(() => {});
  const readySeconds = await navigate(page, base, params);
  const atReady = await page.evaluate(() => {
    const e = window.__engine.engine;
    const zs = e.systems.find((s) => s.name === 'zone-streaming');
    const rc = e.systems.find((s) => s.name === 'region-culling');
    console.timeStamp('ready');
    return { now: performance.now(), tier: e.quality, stream: zs?.stats?.() ?? null, region: rc?.current?.id ?? null, stats: window.__engine.stats(), loadReport: window.__engine.trace.report(), loadLong: window.__engine.trace.longFrames() };
  });
  let roomStatus = null;
  if (spec.room) {
    const deadline = Date.now() + 90_000;
    for (;;) {
      roomStatus = await page.evaluate(() => window.__room?.status() ?? null).catch(() => null);
      if (roomStatus?.ready) break;
      if (Date.now() > deadline) throw new Error('room client never became ready');
      await sleep(200);
    }
  }
  // Tier, then settle at the spawn.
  const tierSwitch = await page.evaluate(async (tier) => {
    const b = window.__engine;
    const from = b.engine.quality;
    if (from === tier) return null;
    const t0 = performance.now();
    b.setQuality(tier);
    return { from, to: tier, callMs: performance.now() - t0 };
  }, spec.tier);
  const route = Routes[spec.route];
  const settle = await page.evaluate(async (start) => {
    const g = window.__game, e = window.__engine.engine;
    const zs = e.systems.find((s) => s.name === 'zone-streaming');
    const t0 = performance.now();
    let error = null;
    try {
      if (start) await g.teleport(start[0], start[1]);
      await g.systems.terrain.settled(60_000);
      if (zs?.settled) await zs.settled(60_000);
    } catch (err) { error = String(err); }
    return { ms: performance.now() - t0, error, start: g.state().position };
  }, route.start);
  await sleep(3000);
  const heapBefore = await jsHeap(page);
  const traffic0 = spec.room ? await page.evaluate(() => window.__room.traffic()) : null;
  const roomStats0 = spec.room ? await fetch(`http://127.0.0.1:${room.port}/rooms/${roomId}`).then((r) => r.json()).catch(() => null) : null;
  if (spec.cdp && spec.cdpFrom === 'walk') { stopTracing = await startTracing(browser, traceFile); await sleep(500); }
  const walk = await page.evaluate(async ({ seconds, route }) => {
    const g = window.__game, b = window.__engine, e = b.engine;
    const rc = e.systems.find((s) => s.name === 'region-culling');
    const zs = e.systems.find((s) => s.name === 'zone-streaming');
    const p = g.game.player.state;
    const tr = b.trace;
    tr.enable({ longFrameMs: 33.3, keep: 3000, console: false });
    tr.clear();
    const stream0 = zs?.stats?.() ?? null;
    const grows0 = g.game.nature?.grows ?? null;
    const bakes0 = g.systems.terrain.stats?.tilesBaked ?? null;
    console.timeStamp('walk-start');
    const t0 = performance.now();
    g.input.inject('move', { x: 0, y: 1 });
    const log = [];
    const regions = [];
    const stuck = [];
    let wp = 0;
    let lastRegion = rc?.current?.id ?? null;
    let check = { at: t0, x: p.position.x, z: p.position.z };
    while (performance.now() - t0 < seconds * 1000) {
      const t = await new Promise((r) => requestAnimationFrame(r));
      const now = performance.now();
      const pos = p.position;
      while (wp < route.length && Math.hypot(route[wp][0] - pos.x, route[wp][1] - pos.z) < 6) wp++;
      if (wp < route.length) {
        const [x, z] = route[wp];
        p.yaw = Math.atan2(-(x - pos.x), -(z - pos.z));
      } else g.input.inject('move', null);
      const region = rc?.current?.id ?? null;
      if (region !== lastRegion) {
        regions.push({ at: now - t0, from: lastRegion, to: region, x: pos.x, z: pos.z });
        lastRegion = region;
      }
      log.push([t - t0, now - t0, pos.x, pos.y, pos.z, e.frameIndex, wp]);
      if (now - check.at > 3000) {
        if (Math.hypot(pos.x - check.x, pos.z - check.z) < 2) stuck.push({ at: now - t0, x: pos.x, z: pos.z, wp });
        check = { at: now, x: pos.x, z: pos.z };
      }
    }
    g.input.inject('move', null);
    console.timeStamp('walk-end');
    const t1 = performance.now();
    return {
      t0, t1, log, regions, stuck, wpReached: wp,
      long: tr.longFrames(), report: tr.report(), audits: tr.audits(),
      stream0, stream1: zs?.stats?.() ?? null,
      grows: grows0 === null ? null : g.game.nature.grows - grows0,
      bakes: bakes0 === null ? null : g.systems.terrain.stats.tilesBaked - bakes0,
      final: g.state().position,
    };
  }, { seconds, route: route.wps });
  const heapAfter = await jsHeap(page);
  const traffic1 = spec.room ? await page.evaluate(() => window.__room.traffic()) : null;
  const roomStats1 = spec.room ? await fetch(`http://127.0.0.1:${room.port}/rooms/${roomId}`).then((r) => r.json()).catch(() => null) : null;
  const roomStatus1 = spec.room ? await page.evaluate(() => window.__room.status()) : null;
  const corrections = spec.room ? await page.evaluate(() => window.__room.corrections?.() ?? null).catch(() => null) : null;
  const traceInfo = stopTracing ? await stopTracing() : null;
  if (spec.room) await page.evaluate(() => window.__room?.session.close()).catch(() => {});
  await context.close();
  const result = {
    label: tag, tier: spec.tier, cdp: spec.cdp, cdpFrom: spec.cdp ? spec.cdpFrom : null, room: spec.room, roomId, seconds, routeName: spec.route, route, navStartedAt: new Date(navStart).toISOString(),
    readySeconds, atReady, roomStatus, roomStatus1, tierSwitch, settle, heapBefore, heapAfter,
    traffic: traffic0 && traffic1 ? { seconds: (walk.t1 - walk.t0) / 1000, upBytes: traffic1.bytesOut - traffic0.bytesOut, downBytes: traffic1.bytesIn - traffic0.bytesIn } : null,
    roomStats0, roomStats1, corrections,
    walk, traceFile: stopTracing ? traceFile : null, traceInfo, errors,
  };
  await writeFile(join(out, `${tag}.json`), JSON.stringify(result));
  await writeFile(join(out, `${tag}.console.log`), consoleLines.join('\n'));
  const iv = [];
  for (let i = 1; i < walk.log.length; i++) iv.push(walk.log[i][0] - walk.log[i - 1][0]);
  const s = [...iv].sort((a, b) => a - b);
  const last = walk.log.at(-1);
  console.log(`[${tag}] ready ${readySeconds.toFixed(1)} s · ${iv.length} frames · median ${s[Math.floor(s.length / 2)]?.toFixed(1)} · max ${s.at(-1)?.toFixed(1)} · >33ms ${iv.filter((x) => x > 33.3).length} · engine long ${walk.long.length} · regions ${walk.regions.map((r) => r.to).join('>')} · wp ${walk.wpReached}/${route.wps.length} · at ${last?.[2].toFixed(0)},${last?.[4].toFixed(0)} · stuck ${walk.stuck.length}${traceInfo ? ` · trace ${traceInfo.events} events, loss ${traceInfo.dataLossOccurred}` : ''}`);
  return result;
}

let room = null;
if (specs.some((s) => s.room)) {
  room = await startRoomServer();
  process.env.ROOM_SERVER = `http://127.0.0.1:${room.port}`;
  console.log(`room server on ${room.port}`);
}
const preview = await startPreview();
console.log(`preview on ${preview.base}`);
const browser = await launch();
try {
  for (const spec of specs) {
    try {
      await runOne(browser, preview.base, spec, room);
    } catch (error) {
      console.error(`[${spec.label}] failed: ${error.stack ?? error}`);
      await writeFile(join(out, `${spec.label}.error.txt`), String(error.stack ?? error));
    }
  }
} finally {
  await browser.close();
  await stopPreview(preview);
  if (room) {
    await writeFile(join(out, 'room-server.log'), room.log());
    await stopRoomServer(room);
  }
}
console.log('done');
