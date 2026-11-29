// Joins a walk's frame log, the engine trace's long frames and the Chrome trace: every frame over 33.3 ms with its
// time, position, engine cause and CDP top cost; GC, compile and main-thread totals.
// Usage: node analyze.mjs <walk label> [...labels]   (reads walks/<label>.json and walks/<label>.trace.json)
import { createReadStream } from 'node:fs';
import { readFile, writeFile } from 'node:fs/promises';
import { createInterface } from 'node:readline';
import { join } from 'node:path';
import { Measure } from './common.mjs';

const Walks = join(Measure, 'walks');
const SLOW = 33.3;

// --- the engine trace's cause, as core/Trace.ts causeOf() ---------------------------------------------------------------
function gpuText(gpu) {
  const parts = [];
  if (gpu.geometriesAdded > 0) parts.push(`+${gpu.geometriesAdded} geometries`);
  if (gpu.texturesAdded > 0) parts.push(`+${gpu.texturesAdded} textures`);
  if (gpu.programsAdded > 0) parts.push(`+${gpu.programsAdded} programs`);
  return parts.join(' ');
}
function causeOf(frame) {
  const windowStart = frame.at - frame.intervalMs;
  const { spans } = frame;
  const kinds = new Map();
  spans.forEach((span, i) => {
    const from = span.at - span.ms;
    if (from < windowStart - 0.01) return;
    const nested = spans.some((other, j) => {
      if (j === i || other.kind !== span.kind) return false;
      const otherFrom = other.at - other.ms;
      return otherFrom <= from && other.at >= span.at && (otherFrom < from || other.at > span.at || j < i);
    });
    if (nested) return;
    const entry = kinds.get(span.kind) ?? { ms: 0, top: 0, label: '' };
    entry.ms += span.ms;
    if (span.ms > entry.top) { entry.top = span.ms; entry.label = span.label; }
    kinds.set(span.kind, entry);
  });
  let best = { name: 'unknown', detail: '', ms: 0 };
  const consider = (name, detail, ms) => { if (ms > best.ms) best = { name, detail, ms }; };
  for (const [kind, entry] of kinds) consider(kind, entry.label, entry.ms);
  for (const phase of frame.phases) consider(phase.name, '', phase.ms);
  consider('render', gpuText(frame.gpu), frame.renderMs);
  const script = frame.scripts[0];
  consider('outside frame', script ? `${script.fn || script.invoker || 'anonymous'} ${script.source} ${Math.round(script.ms)}` : '', Math.max(0, frame.intervalMs - frame.frameMs));
  return best;
}

// --- Chrome trace ------------------------------------------------------------------------------------------------------
const GcNames = new Set(['MinorGC', 'MajorGC', 'V8.GCScavenger', 'V8.GCFinalizeMC', 'V8.GCIncrementalMarking', 'V8.GCFinalizeMCReduceMemory', 'V8.GCCompactor', 'V8.GC_MC_INCREMENTAL', 'V8.GCIncrementalMarkingStart', 'V8.GCIncrementalMarkingFinalize', 'BlinkGC.AtomicPhase', 'CppGC.AtomicMark', 'V8.GC_MARK_COMPACTOR', 'V8.GC_SCAVENGER', 'V8.GC_MINOR_MARK_SWEEPER', 'V8.GC_MC_BACKGROUND_MARKING', 'V8.GCMinorMS']);
const CompileRe = /^V8\.(Compile|ParseFunction|ParseProgram|CompileLazy|CompileCode|OptimizeCode|CompileFinalization|StreamingCompile|ScriptCompiler)|^v8\.compile|^V8\.Compile|^CompileScript|^v8\.parseOnBackground|^V8\.Parse|wasm/i;
const DawnRe = /pipeline|shader|tint|msl|compile|MTLLibrary|newRenderPipeline|newLibrary|ShaderModule/i;

async function loadTrace(file) {
  const procs = new Map();
  const threads = new Map();
  const events = []; // complete events kept: [pid, tid, ts, dur, name, cat, argsLite]
  const stamps = [];
  const profiles = new Map(); // id -> { pid, tid, startTime, nodes: Map, samples: [], deltas: [] }
  const open = new Map(); // B/E stacks per thread
  const frameEvents = new Map();
  const rl = createInterface({ input: createReadStream(file), crlfDelay: Infinity });
  for await (let line of rl) {
    if (line === '[' || line === ']' || !line) continue;
    if (line.startsWith(',')) line = line.slice(1);
    if (line.endsWith(',')) line = line.slice(0, -1);
    const ev = JSON.parse(line);
    if (ev.ph === 'M') {
      if (ev.name === 'process_name') procs.set(ev.pid, ev.args?.name);
      if (ev.name === 'thread_name') threads.set(`${ev.pid}:${ev.tid}`, ev.args?.name);
      continue;
    }
    if (ev.name === 'TimeStamp') { stamps.push({ ts: ev.ts, message: ev.args?.data?.message, pid: ev.pid }); continue; }
    if (ev.cat?.includes('devtools.timeline.frame') || /^(DroppedFrame|BeginFrame|DrawFrame|ActivateLayerTree|NeedsBeginFrameChanged|PipelineReporter|Commit)$/.test(ev.name)) {
      const k = `${ev.name}|${ev.ph}`;
      frameEvents.set(k, (frameEvents.get(k) ?? 0) + 1);
      if (ev.name === 'DroppedFrame') events.push([ev.pid, ev.tid, ev.ts, 0, 'DroppedFrame', ev.cat, null]);
    }
    if (ev.name === 'Profile' && ev.ph === 'P') {
      profiles.set(`${ev.pid}:${ev.id}`, { pid: ev.pid, tid: ev.tid, startTime: ev.args?.data?.startTime, nodes: new Map(), samples: [], deltas: [] });
      continue;
    }
    if (ev.name === 'ProfileChunk') {
      const p = profiles.get(`${ev.pid}:${ev.id}`);
      if (!p) continue;
      const cpu = ev.args?.data?.cpuProfile;
      for (const n of cpu?.nodes ?? []) p.nodes.set(n.id, { parent: n.parent, fn: n.callFrame?.functionName || '(anonymous)', url: n.callFrame?.url ?? '', line: n.callFrame?.lineNumber ?? -1, code: n.callFrame?.codeType });
      for (const s of cpu?.samples ?? []) p.samples.push(s);
      for (const d of ev.args?.data?.timeDeltas ?? []) p.deltas.push(d);
      continue;
    }
    let dur = null;
    if (ev.ph === 'X') dur = ev.dur ?? 0;
    else if (ev.ph === 'B') { const k = `${ev.pid}:${ev.tid}`; (open.get(k) ?? open.set(k, []).get(k)).push(ev); continue; }
    else if (ev.ph === 'E') {
      const st = open.get(`${ev.pid}:${ev.tid}`);
      const b = st?.pop();
      if (!b) continue;
      dur = ev.ts - b.ts;
      ev.name = b.name; ev.cat = b.cat; ev.ts = b.ts; ev.args = { ...b.args, ...ev.args };
    } else continue;
    const tname = threads.get(`${ev.pid}:${ev.tid}`) ?? 'CrRendererMain';
    const keep = dur >= 1000 || GcNames.has(ev.name) || (ev.name === 'RunTask' && tname === 'CrRendererMain') || CompileRe.test(ev.name) || (ev.cat?.includes('dawn') && DawnRe.test(ev.name)) || ev.name === 'FunctionCall' || ev.name === 'TimerFire' || ev.name === 'FireAnimationFrame';
    if (!keep) continue;
    const d = ev.args?.data;
    const lite = d ? { fn: d.functionName, url: d.url ? d.url.split('/').pop() : undefined, line: d.lineNumber, timerId: d.timerId, before: ev.args?.usedHeapSizeBefore ?? d.usedHeapSizeBefore, after: ev.args?.usedHeapSizeAfter ?? d.usedHeapSizeAfter, type: d.type } : (ev.args?.usedHeapSizeBefore !== undefined ? { before: ev.args.usedHeapSizeBefore, after: ev.args.usedHeapSizeAfter } : null);
    events.push([ev.pid, ev.tid, ev.ts, dur, ev.name, ev.cat, lite]);
  }
  // Sample times.
  for (const p of profiles.values()) {
    p.times = [];
    let t = p.startTime;
    for (const d of p.deltas) { t += d; p.times.push(t); }
    // timeDeltas can be negative: order the samples by time so every weight (time to the next sample) is >= 0.
    const order = p.times.map((_, i) => i).sort((a, b) => p.times[a] - p.times[b]);
    p.samples = order.map((i) => p.samples[i]);
    p.times = order.map((i) => p.times[i]);
  }
  return { procs, threads, events, stamps, profiles, frameEvents };
}

/** The renderer main thread that ran the game: the CrRendererMain with the most RunTask time. */
function mainThread(trace) {
  const busy = new Map();
  for (const [pid, tid, , dur, name] of trace.events) {
    const k = `${pid}:${tid}`;
    if (trace.threads.get(k) !== 'CrRendererMain' || name !== 'RunTask') continue;
    busy.set(k, (busy.get(k) ?? 0) + dur);
  }
  return [...busy].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
}

function topSelf(trace, threadKey, fromUs, toUs, limit = 5) {
  const out = new Map();
  let total = 0;
  for (const p of trace.profiles.values()) {
    if (`${p.pid}:${p.tid}` !== threadKey) continue;
    for (let i = 0; i < p.samples.length; i++) {
      const t = p.times[i];
      if (t < fromUs || t > toUs) continue;
      const next = p.times[i + 1] ?? t;
      const w = Math.min(next - t, 5000);
      const n = p.nodes.get(p.samples[i]);
      if (!n) continue;
      if (n.fn === '(idle)' || n.fn === '(program)' && false) continue;
      const key = `${n.fn} ${n.url ? n.url.split('/').pop() : ''}${n.line >= 0 ? ':' + (n.line + 1) : ''}`.trim();
      out.set(key, (out.get(key) ?? 0) + w);
      total += w;
    }
  }
  return { sampledMs: total / 1000, top: [...out].sort((a, b) => b[1] - a[1]).slice(0, limit).map(([fn, us]) => ({ fn, ms: +(us / 1000).toFixed(1) })) };
}

/** Inclusive time of named callers (stack walk) inside a window: which game/engine function the time sits under. */
function topInclusive(trace, threadKey, fromUs, toUs, limit = 6) {
  const out = new Map();
  for (const p of trace.profiles.values()) {
    if (`${p.pid}:${p.tid}` !== threadKey) continue;
    for (let i = 0; i < p.samples.length; i++) {
      const t = p.times[i];
      if (t < fromUs || t > toUs) continue;
      const w = Math.min((p.times[i + 1] ?? t) - t, 5000);
      const seen = new Set();
      let id = p.samples[i];
      while (id !== undefined) {
        const n = p.nodes.get(id);
        if (!n) break;
        if (n.url && n.fn !== '(anonymous)' && !seen.has(n.fn)) {
          seen.add(n.fn);
          const key = `${n.fn} ${n.url.split('/').pop()}${n.line >= 0 ? ':' + (n.line + 1) : ''}`;
          out.set(key, (out.get(key) ?? 0) + w);
        }
        id = n.parent;
      }
    }
  }
  return [...out].sort((a, b) => b[1] - a[1]).slice(0, limit).map(([fn, us]) => ({ fn, ms: +(us / 1000).toFixed(1) }));
}

function overlap(a0, a1, b0, b1) { return Math.max(0, Math.min(a1, b1) - Math.max(a0, b0)); }

/** What the Chrome trace shows inside [a, b] (µs): main-thread tasks, GC, top functions, GPU-process work, Dawn compiles. */
function windowCost(trace, main, gpuThreads, a, b) {
  const tasks = trace.events.filter(([pid, tid, ts, dur, name]) => `${pid}:${tid}` === main && name === 'RunTask' && overlap(ts, ts + dur, a, b) > 0).sort((p, q) => q[3] - p[3]);
  const gc = trace.events.filter(([pid, tid, ts, dur, name]) => `${pid}:${tid}` === main && (name === 'MinorGC' || name === 'MajorGC') && overlap(ts, ts + dur, a, b) > 0);
  const inner = trace.events.filter(([pid, tid, ts, dur, name]) => `${pid}:${tid}` === main && name !== 'RunTask' && name !== 'ThreadControllerImpl::RunTask' && dur >= 2000 && overlap(ts, ts + dur, a, b) > 0).sort((p, q) => q[3] - p[3]).slice(0, 4);
  const gpu = trace.events.filter(([pid, tid, ts, dur]) => gpuThreads.includes(`${pid}:${tid}`) && dur >= 2000 && overlap(ts, ts + dur, a, b) > 0).sort((p, q) => q[3] - p[3]).slice(0, 3);
  const gpuMain = trace.events.filter(([pid, tid, ts, dur, name]) => trace.threads.get(`${pid}:${tid}`) === 'CrGpuMain' && trace.procs.get(pid) === 'GPU Process' && name === 'GPUTask' && overlap(ts, ts + dur, a, b) > 0);
  const dawn = trace.events.filter(([, , ts, dur, name, cat]) => cat?.includes('dawn') && DawnRe.test(name) && overlap(ts, ts + dur, a, b) > 0);
  const pipelines = dawn.filter((e) => /APICreate(Render|Compute)Pipeline$/.test(e[4]));
  const self = topSelf(trace, main, a, b, 5);
  return {
    longestTaskMs: tasks[0] ? +(tasks[0][3] / 1000).toFixed(1) : 0,
    mainBusyMs: +(tasks.reduce((s, t) => s + overlap(t[2], t[2] + t[3], a, b), 0) / 1000).toFixed(1),
    gcMs: +(gc.reduce((s, t) => s + t[3], 0) / 1000).toFixed(1),
    inner: inner.map(([, , , dur, name, , lite]) => `${name}${lite?.fn ? ' ' + lite.fn : ''}${lite?.url ? ' ' + lite.url : ''} ${(dur / 1000).toFixed(1)}`),
    topSelf: self.top.map((t) => `${t.fn} ${t.ms}`),
    topInclusive: topInclusive(trace, main, a, b, 6).map((t) => `${t.fn} ${t.ms}`),
    gpuMainBusyMs: +(gpuMain.reduce((s, t) => s + overlap(t[2], t[2] + t[3], a, b), 0) / 1000).toFixed(1),
    gpuProcess: gpu.map(([pid, tid, , dur, name]) => `${trace.threads.get(`${pid}:${tid}`)} ${name} ${(dur / 1000).toFixed(1)}`),
    syncPipelines: { count: pipelines.length, ms: +(pipelines.reduce((s, t) => s + t[3], 0) / 1000).toFixed(1) },
    dawnCompile: { count: dawn.length, ms: +(dawn.reduce((s, t) => s + t[3], 0) / 1000).toFixed(1), names: [...new Set(dawn.map((t) => t[4]))].slice(0, 4) },
  };
}

function gpuThreadsOf(trace) {
  return [...trace.threads].filter(([k, n]) => trace.procs.get(+k.split(':')[0]) === 'GPU Process' && /CrGpuMain|Dawn|GpuWatchdog|VizCompositor/.test(n ?? '')).map(([k]) => k);
}

/** Per 10 s of the walk: rAF callback (FireAnimationFrame) time on the main thread and GPU main busy; walk-wide top functions. */
async function profileWalk(label) {
  const run = JSON.parse(await readFile(join(Walks, `${label}.json`), 'utf8'));
  const trace = await loadTrace(run.traceFile);
  const main = mainThread(trace);
  const mainPid = +main.split(':')[0];
  const start = trace.stamps.find((s) => s.message === 'walk-start' && s.pid === mainPid);
  const a = start.ts, b = a + (run.walk.t1 - run.walk.t0) * 1000;
  const fafs = trace.events.filter(([pid, tid, ts, dur, name]) => `${pid}:${tid}` === main && name === 'FireAnimationFrame' && ts >= a && ts <= b);
  const gpuMain = trace.events.filter(([pid, tid, ts, dur, name]) => trace.threads.get(`${pid}:${tid}`) === 'CrGpuMain' && trace.procs.get(pid) === 'GPU Process' && name === 'GPUTask' && ts >= a && ts <= b);
  const buckets = [];
  for (let t = 0; t < (b - a) / 1e6; t += 10) {
    const x0 = a + t * 1e6, x1 = x0 + 10e6;
    const d = fafs.filter((e) => e[2] >= x0 && e[2] < x1).map((e) => e[3] / 1000).sort((p, q) => p - q);
    const g = gpuMain.filter((e) => e[2] >= x0 && e[2] < x1).reduce((s, e) => s + e[3], 0) / 1000;
    buckets.push({ s: t, rafCallbacks: d.length, medianMs: +(d[Math.floor(d.length / 2)] ?? 0).toFixed(1), p90Ms: +(d[Math.floor(d.length * 0.9)] ?? 0).toFixed(1), over16: d.filter((x) => x > 16.7).length, gpuMainBusyMs: +g.toFixed(0) });
  }
  const res = { label, buckets, topSelf: topSelf(trace, main, a, b, 15).top, topInclusive: topInclusive(trace, main, a, b, 25) };
  await writeFile(join(Walks, `${label}.profile.json`), JSON.stringify(res, null, 1));
  console.log(label);
  for (const x of buckets) console.log(`  ${x.s}s: ${x.rafCallbacks} cb, median ${x.medianMs}, p90 ${x.p90Ms}, >16.7 ${x.over16}, gpu main ${x.gpuMainBusyMs} ms`);
  console.log('  top self', JSON.stringify(res.topSelf.slice(0, 10)));
  console.log('  top inclusive', JSON.stringify(res.topInclusive.slice(0, 14)));
}

/** Lists every kept event (>= 1 ms) of the GPU process and the main thread inside [from, to] s of the walk. */
async function windowEvents(label, from, to) {
  const run = JSON.parse(await readFile(join(Walks, `${label}.json`), 'utf8'));
  const trace = await loadTrace(run.traceFile);
  const main = mainThread(trace);
  const mainPid = +main.split(':')[0];
  const start = trace.stamps.find((s) => s.message === 'walk-start' && s.pid === mainPid);
  const a = start.ts + from * 1e6, b = start.ts + to * 1e6;
  const rows = trace.events.filter(([pid, tid, ts, dur]) => (trace.procs.get(pid) === 'GPU Process' || `${pid}:${tid}` === main) && dur >= 1000 && overlap(ts, ts + dur, a, b) > 0)
    .sort((p, q) => p[2] - q[2])
    .map(([pid, tid, ts, dur, name, cat, lite]) => `${((ts - start.ts) / 1e6).toFixed(3)}s ${(dur / 1000).toFixed(1)}ms ${trace.procs.get(pid)}/${trace.threads.get(`${pid}:${tid}`)} ${cat} ${name}${lite?.fn ? ' ' + lite.fn : ''}`);
  console.log(rows.join('\n'));
  const self = topSelf(trace, main, a, b, 12);
  console.log('main top self', JSON.stringify(self));
}

async function analyseSwitch(name = 'switch') {
  const dir = join(Measure, name);
  const run = JSON.parse(await readFile(join(dir, 'switch.json'), 'utf8'));
  const trace = await loadTrace(join(dir, 'switch.trace.json'));
  const main = mainThread(trace);
  const gpuThreads = gpuThreadsOf(trace);
  const mainPid = +main.split(':')[0];
  const out = { readySeconds: run.readySeconds, dataLossOccurred: run.dataLossOccurred, switches: [] };
  for (const r of run.runs) {
    const stamp = trace.stamps.find((s) => s.message === `switch-${r.tier}` && s.pid === mainPid) ?? trace.stamps.find((s) => s.message === `switch-${r.tier}`);
    const offsetUs = stamp ? stamp.ts - r.t0 * 1000 : null;
    const slow = [];
    let prev = 0;
    for (const [at, ms] of r.intervals) {
      if (ms > SLOW && offsetUs !== null) {
        const a = (r.t0 + at - ms) * 1000 + offsetUs, b = (r.t0 + at) * 1000 + offsetUs;
        slow.push({ atS: +((at) / 1000).toFixed(2), ms: +ms.toFixed(1), cdp: windowCost(trace, main, gpuThreads, a, b) });
      }
      prev = at;
    }
    const a = r.t0 * 1000 + offsetUs, b = a + r.intervals.at(-1)[0] * 1000;
    const total = windowCost(trace, main, gpuThreads, a, b);
    const stallMs = r.intervals.filter(([, ms]) => ms > SLOW).reduce((s, [, ms]) => s + ms, 0);
    out.switches.push({ to: r.tier, callMs: r.callMs, stallMs: +stallMs.toFixed(0), slow, window: { seconds: (b - a) / 1e6, ...total }, engineReport: r.report, engineLong: r.long.map((f) => ({ atMs: Math.round(f.at - r.t0), intervalMs: Math.round(f.intervalMs), frameMs: Math.round(f.frameMs), renderMs: Math.round(f.renderMs), cause: (() => { const c = causeOf(f); return `${c.name} ${c.detail} ${Math.round(c.ms)}`; })(), gpu: f.gpu })) });
  }
  await writeFile(join(dir, 'switch.analysis.json'), JSON.stringify(out, null, 1));
  for (const sw of out.switches) console.log(`switch to ${sw.to}: stall ${sw.stallMs} ms; window pipelines ${JSON.stringify(sw.window.syncPipelines)}; gpu main busy ${sw.window.gpuMainBusyMs}; slow ${sw.slow.map((x) => `${x.ms}@${x.atS}`).join(' ')}`);
}

async function analyse(label) {
  const run = JSON.parse(await readFile(join(Walks, `${label}.json`), 'utf8'));
  const walk = run.walk;
  const log = walk.log; // [rafT-t0, now-t0, x, y, z, frameIndex, wp]
  // rAF intervals.
  const frames = [];
  for (let i = 1; i < log.length; i++) frames.push({ i, start: log[i - 1][0], end: log[i][0], ms: log[i][0] - log[i - 1][0], x: log[i][2], y: log[i][3], z: log[i][4], frame: log[i][5] });
  const sorted = frames.map((f) => f.ms).sort((a, b) => a - b);
  const summary = {
    frames: frames.length,
    medianMs: sorted[Math.floor(sorted.length / 2)],
    p99Ms: sorted[Math.ceil(sorted.length * 0.99) - 1],
    maxMs: sorted.at(-1),
    over33: frames.filter((f) => f.ms > SLOW).length,
    over50: frames.filter((f) => f.ms > 50).length,
    over100: frames.filter((f) => f.ms > 100).length,
    droppedVsyncs: frames.reduce((n, f) => n + Math.max(0, Math.round(f.ms / (1000 / 60)) - 1), 0),
    distanceM: (() => { let d = 0; for (let i = 1; i < log.length; i++) d += Math.hypot(log[i][2] - log[i - 1][2], log[i][4] - log[i - 1][4]); return d; })(),
  };
  // Engine long frames, relative to walk start.
  const long = walk.long.map((f) => ({ ...f, rel: f.at - walk.t0, cause: causeOf(f) }));
  let trace = null, main = null, offsetUs = null, gpuThreads = [];
  if (run.traceFile) {
    trace = await loadTrace(run.traceFile);
    main = mainThread(trace);
    const mainPid = main ? +main.split(':')[0] : null;
    const start = trace.stamps.find((s) => s.message === 'walk-start' && s.pid === mainPid) ?? trace.stamps.find((s) => s.message === 'walk-start');
    if (start) offsetUs = start.ts - walk.t0 * 1000;
    gpuThreads = gpuThreadsOf(trace);
  }
  const toUs = (relMs) => (walk.t0 + relMs) * 1000 + offsetUs;
  const inTrace = trace && offsetUs !== null;

  // Slow frames: rAF intervals over 33.3 ms, joined to engine long frames by overlap.
  const slow = frames.filter((f) => f.ms > SLOW).map((f) => {
    const eng = long.filter((l) => overlap(l.rel - l.intervalMs, l.rel, f.start, f.end) > 0).sort((a, b) => b.intervalMs - a.intervalMs);
    const e = eng[0];
    const row = {
      atS: +(f.end / 1000).toFixed(2), ms: +f.ms.toFixed(1), frame: f.frame, x: +f.x.toFixed(0), z: +f.z.toFixed(0), y: +f.y.toFixed(0),
      engine: e ? { intervalMs: +e.intervalMs.toFixed(1), frameMs: +e.frameMs.toFixed(1), renderMs: +e.renderMs.toFixed(1), cause: `${e.cause.name}${e.cause.detail ? ' ' + e.cause.detail : ''} ${Math.round(e.cause.ms)} ms`, causeName: e.cause.name, phases: e.phases.slice(0, 3).map((p) => `${p.name} ${p.ms.toFixed(1)}`), spans: [...e.spans].sort((a, b) => b.ms - a.ms).slice(0, 4).map((s) => `${s.kind} ${s.label} ${s.ms.toFixed(1)}`), gpu: e.gpu, heapDeltaMB: e.heapDeltaMB === null ? null : +e.heapDeltaMB.toFixed(1), scripts: e.scripts.slice(0, 3).map((s) => `${s.fn || s.invoker} ${s.source} ${Math.round(s.ms)}`) } : null,
    };
    if (inTrace) row.cdp = windowCost(trace, main, gpuThreads, toUs(f.start), toUs(f.end));
    return row;
  });
  // Engine long frames that no rAF interval over 33.3 ms covered (time inside frame() over 33.3 ms while vsync held).
  const engineOnly = long.filter((l) => !frames.some((f) => f.ms > SLOW && overlap(l.rel - l.intervalMs, l.rel, f.start, f.end) > 0)).map((l) => ({ atS: +(l.rel / 1000).toFixed(2), intervalMs: +l.intervalMs.toFixed(1), frameMs: +l.frameMs.toFixed(1), cause: `${l.cause.name} ${l.cause.detail} ${Math.round(l.cause.ms)}` }));

  // Totals over the walk window.
  let totals = null;
  if (inTrace) {
    const a = toUs(0), b = toUs(walk.t1 - walk.t0);
    const inWin = (ts, dur) => overlap(ts, ts + dur, a, b) > 0;
    const onMain = trace.events.filter(([pid, tid, ts, dur]) => `${pid}:${tid}` === main && inWin(ts, dur));
    const tasks = onMain.filter((e) => e[4] === 'RunTask');
    const gcMain = onMain.filter((e) => e[4] === 'MinorGC' || e[4] === 'MajorGC');
    const v8gc = onMain.filter((e) => GcNames.has(e[4]) && e[4] !== 'MinorGC' && e[4] !== 'MajorGC');
    const gcOther = trace.events.filter(([pid, tid, ts, dur, name]) => `${pid}:${tid}` !== main && (name === 'MinorGC' || name === 'MajorGC') && inWin(ts, dur));
    const compileMain = onMain.filter((e) => CompileRe.test(e[4]));
    const dawnAll = trace.events.filter(([, , ts, dur, name, cat]) => cat?.includes('dawn') && DawnRe.test(name) && inWin(ts, dur));
    const dawnByName = new Map();
    for (const e of dawnAll) { const v = dawnByName.get(e[4]) ?? { count: 0, ms: 0, maxMs: 0 }; v.count++; v.ms += e[3] / 1000; v.maxMs = Math.max(v.maxMs, e[3] / 1000); dawnByName.set(e[4], v); }
    const long50 = tasks.filter((t) => t[3] > 50_000).sort((p, q) => q[3] - p[3]);
    const dropped = trace.events.filter(([pid, , ts, , name]) => name === 'DroppedFrame' && ts >= a && ts <= b).length;
    const timers = onMain.filter((e) => e[4] === 'TimerFire' && e[3] > 30_000).map(([, , ts, dur, , , lite]) => ({ atS: +((ts - a) / 1e6).toFixed(2), ms: +(dur / 1000).toFixed(1), timerId: lite?.timerId }));
    const pipelineSamples = (() => {
      let us = 0;
      for (const p of trace.profiles.values()) {
        if (`${p.pid}:${p.tid}` !== main) continue;
        for (let i = 0; i < p.samples.length; i++) {
          const t = p.times[i];
          if (t < a || t > b) continue;
          let id = p.samples[i];
          while (id !== undefined) { const n = p.nodes.get(id); if (!n) break; if (/createRenderPipeline|createComputePipeline|createShaderModule|_createRenderPipeline|getForRender|_needsUpdate.*Pipeline/.test(n.fn)) { us += Math.min((p.times[i + 1] ?? t) - t, 5000); break; } id = n.parent; }
        }
      }
      return us / 1000;
    })();
    totals = {
      windowS: (b - a) / 1e6,
      mainThread: {
        busyMs: +(tasks.reduce((s, t) => s + overlap(t[2], t[2] + t[3], a, b), 0) / 1000).toFixed(0),
        tasks: tasks.length,
        tasksOver50: long50.length,
        tasksOver50Ms: +(long50.reduce((s, t) => s + t[3], 0) / 1000).toFixed(0),
        longTasks: long50.slice(0, 25).map(([, , ts, dur]) => ({ atS: +((ts - a) / 1e6).toFixed(2), ms: +(dur / 1000).toFixed(1), topSelf: topSelf(trace, main, ts, ts + dur, 4).top.map((t) => `${t.fn} ${t.ms}`), topInclusive: topInclusive(trace, main, ts, ts + dur, 5).map((t) => `${t.fn} ${t.ms}`) })),
        longTimers: timers,
      },
      gc: {
        mainPauses: gcMain.length,
        mainTotalMs: +(gcMain.reduce((s, e) => s + e[3], 0) / 1000).toFixed(1),
        mainMaxMs: +(gcMain.reduce((m, e) => Math.max(m, e[3]), 0) / 1000).toFixed(1),
        mainMajor: gcMain.filter((e) => e[4] === 'MajorGC').length,
        mainMinor: gcMain.filter((e) => e[4] === 'MinorGC').length,
        mainOver5ms: gcMain.filter((e) => e[3] > 5000).map(([, , ts, dur, name, , lite]) => ({ atS: +((ts - a) / 1e6).toFixed(2), name, ms: +(dur / 1000).toFixed(1), freedMB: lite?.before && lite?.after ? +((lite.before - lite.after) / 1048576).toFixed(1) : null })),
        v8GcEventsMainMs: +(v8gc.reduce((s, e) => s + e[3], 0) / 1000).toFixed(1),
        otherThreadsMs: +(gcOther.reduce((s, e) => s + e[3], 0) / 1000).toFixed(1),
        otherThreadsMaxMs: +(gcOther.reduce((m, e) => Math.max(m, e[3]), 0) / 1000).toFixed(1),
      },
      compile: {
        v8MainMs: +(compileMain.reduce((s, e) => s + e[3], 0) / 1000).toFixed(1),
        v8MainCount: compileMain.length,
        dawn: [...dawnByName].sort((p, q) => q[1].ms - p[1].ms).slice(0, 12).map(([name, v]) => ({ name, count: v.count, ms: +v.ms.toFixed(1), maxMs: +v.maxMs.toFixed(1) })),
        pipelineCreateSampledMainMs: +pipelineSamples.toFixed(1),
      },
      droppedFrameEvents: dropped,
      frameEventKinds: Object.fromEntries(trace.frameEvents),
    };
  }
  // Load phase (navigation to walk start) from the same trace: pipeline compile, long tasks.
  let load = null;
  if (inTrace && run.cdpFrom !== 'walk') {
    const nav = trace.events.filter((e) => `${e[0]}:${e[1]}` === main).reduce((m, e) => Math.min(m, e[2]), Infinity);
    const a = nav, b = toUs(0);
    const inWin = (ts, dur) => overlap(ts, ts + dur, a, b) > 0;
    const dawnAll = trace.events.filter(([, , ts, dur, name, cat]) => cat?.includes('dawn') && DawnRe.test(name) && inWin(ts, dur));
    const tasks = trace.events.filter(([pid, tid, ts, dur, name]) => `${pid}:${tid}` === main && name === 'RunTask' && inWin(ts, dur));
    const long50 = tasks.filter((t) => t[3] > 50_000).sort((p, q) => q[3] - p[3]);
    load = {
      windowS: (b - a) / 1e6,
      dawnCompileCount: dawnAll.length,
      dawnCompileMs: +(dawnAll.reduce((s, e) => s + e[3], 0) / 1000).toFixed(1),
      dawnMaxMs: +(dawnAll.reduce((m, e) => Math.max(m, e[3]), 0) / 1000).toFixed(1),
      tasksOver50: long50.length,
      longest: long50.slice(0, 8).map(([, , ts, dur]) => ({ atS: +((ts - a) / 1e6).toFixed(2), ms: +(dur / 1000).toFixed(1), topInclusive: topInclusive(trace, main, ts, ts + dur, 4).map((t) => `${t.fn} ${t.ms}`) })),
    };
  }
  const result = { label, tier: run.tier, cdp: run.cdp, room: run.room, readySeconds: run.readySeconds, atReady: { tier: run.atReady.tier, stream: run.atReady.stream, region: run.atReady.region, loadReport: run.atReady.loadReport }, tierSwitch: run.tierSwitch, settle: run.settle, summary, regions: walk.regions, stuck: walk.stuck, wpReached: walk.wpReached, final: walk.final, stream0: walk.stream0, stream1: walk.stream1, grows: walk.grows, bakes: walk.bakes, engineReport: walk.report, engineLong: long.length, slow, engineOnly, totals, load, traceInfo: run.traceInfo, heapMB: { before: run.heapBefore.used / 1048576, after: run.heapAfter.used / 1048576 }, traffic: run.traffic, roomStats0: run.roomStats0?.stats ?? null, roomStats1: run.roomStats1?.stats ?? null, roomStatus: run.roomStatus1, errors: run.errors };
  await writeFile(join(Walks, `${label}.analysis.json`), JSON.stringify(result, null, 1));
  console.log(`${label}: ${summary.frames} frames, median ${summary.medianMs.toFixed(1)}, p99 ${summary.p99Ms.toFixed(1)}, max ${summary.maxMs.toFixed(1)}, >33 ${summary.over33}, >50 ${summary.over50}, >100 ${summary.over100}, dropped vsyncs ${summary.droppedVsyncs}, ${summary.distanceM.toFixed(0)} m; engine long ${long.length}, engine-only ${engineOnly.length}`);
  if (totals) console.log(`  main busy ${totals.mainThread.busyMs} ms, tasks>50 ${totals.mainThread.tasksOver50}; GC main ${totals.gc.mainTotalMs} ms in ${totals.gc.mainPauses}, max ${totals.gc.mainMaxMs}; v8 compile ${totals.compile.v8MainMs} ms; dawn ${JSON.stringify(totals.compile.dawn.slice(0, 3))}; dropped ${totals.droppedFrameEvents}`);
  return result;
}

if (process.argv[2] === '--window') await windowEvents(process.argv[3], +process.argv[4], +process.argv[5]);
else if (process.argv[2] === '--profile') { for (const l of process.argv.slice(3)) await profileWalk(l); }
else if (process.argv[2] === '--switch') await analyseSwitch(process.argv[3] ?? 'switch');
else for (const label of process.argv.slice(2)) await analyse(label);
