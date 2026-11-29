// Renders the measured JSON into markdown tables (tables.md) for report.md.
import { readFile, writeFile, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { Measure } from './common.mjs';

const f1 = (x) => (x === null || x === undefined || Number.isNaN(x) ? '—' : (+x).toFixed(1));
const f2 = (x) => (x === null || x === undefined || Number.isNaN(x) ? '—' : (+x).toFixed(2));
const k = (x) => (x === null || x === undefined ? '—' : x >= 1e6 ? `${(x / 1e6).toFixed(2)} M` : x >= 1e3 ? `${(x / 1e3).toFixed(0)} k` : String(x));
const out = [];
const table = (head, rows) => {
  out.push(`| ${head.join(' | ')} |`, `|${head.map(() => '---').join('|')}|`, ...rows.map((r) => `| ${r.join(' | ')} |`), '');
};

// --- views ---
const views = {};
for (const tier of ['medium', 'high']) {
  const p = join(Measure, 'views', `views-${tier}.json`);
  if (existsSync(p)) views[tier] = JSON.parse(await readFile(p, 'utf8'));
}
out.push('### Budget by stage, per view and tier (1920×1080, DPR 1, stepped frames after the view settled)', '');
table(['tier', 'view', 'region', 'CPU in frame() traced', 'of it render()', 'of it systems', 'pipelined ms/frame', 'serial CPU', 'serial CPU + GPU wait', 'GPU after submit (est.)', 'GPU timestamp pass sum', 'draws', 'triangles', 'pipelines (cached)', 'programs', 'geometries', 'textures', 'render targets', 'GPU mem (three info)', 'JS heap', 'live 3 s rAF median / max'],
  Object.entries(views).flatMap(([tier, run]) => run.views.map((v) => [tier, v.view, v.region ?? 'none (all draw)', f2(v.traced.frameMs), f2(v.traced.renderMs), f2(v.traced.frameMs - v.traced.renderMs), f2(v.msPerFrame), f1(v.serialMedian.cpuMs), f1(v.serialMedian.cpuPlusGpuWaitMs), f1(v.serialMedian.cpuPlusGpuWaitMs - v.serialMedian.cpuMs), f1(v.gpu?.passSumMs), v.drawCalls, k(v.triangles), v.pipelines?.cached ?? '—', v.memory.programs, v.memory.geometries, v.memory.textures, v.memory.renderTargets, v.memory.total ? `${(v.memory.total / 1048576).toFixed(0)} MB` : '—', `${v.jsHeapUsedMB.toFixed(0)} MB`, `${f1(v.live.medianMs)} / ${f1(v.live.maxMs)}`])));

for (const [tier, run] of Object.entries(views)) {
  const worst = [...run.views].sort((a, b) => b.serialMedian.cpuPlusGpuWaitMs - a.serialMedian.cpuPlusGpuWaitMs)[0];
  const spawn = run.views.find((v) => v.view === 'spawn');
  out.push(`GPU timestamp queries by pass, ${tier}: spawn and ${worst.view} (ms per pass, mean of ${spawn.gpu?.timedFrames ?? 0} frames; see caveat):`, '');
  const names = [...new Set([...(spawn.gpu?.passes ?? []), ...(worst.gpu?.passes ?? [])].map((p) => p.name))];
  table(['pass', 'spawn', worst.view], names.map((n) => [n, f2(spawn.gpu?.passes.find((p) => p.name === n)?.ms), f2(worst.gpu?.passes.find((p) => p.name === n)?.ms)]));
}

// --- load, first live, tier switches (views run) ---
out.push('### Load, first live seconds and tier switches (views run)', '');
table(['context', 'cache', 'ready s', 'first 10 s live: frames / >33 ms / max ms', 'engine long frames during load (>50 ms)'],
  Object.entries(views).map(([tier, run]) => [tier, run.cacheState.split(' ')[0], f1(run.readySeconds), `${run.firstLive.summary.frames} / ${run.firstLive.summary.over33} / ${f1(run.firstLive.summary.maxMs)}`, run.load.longFrames.map((l) => `${Math.round(l.intervalMs)}`).join(', ')]));
table(['context', 'switch', 'setQuality() call ms', 'slow intervals in the 8 s after (ms)', 'stall total ms'],
  Object.entries(views).flatMap(([tier, run]) => run.switches.map((s) => [tier, `${s.from}→${s.to}`, f1(s.callMs), s.intervals.filter((i) => i.ms > 33.3).map((i) => `${Math.round(i.ms)}@${(i.at / 1000).toFixed(2)}s`).join(', '), Math.round(s.intervals.filter((i) => i.ms > 33.3).reduce((a, i) => a + i.ms, 0))])));

// --- walks ---
const files = (await readdir(join(Measure, 'walks'))).filter((f) => f.endsWith('.analysis.json')).sort();
const walks = [];
for (const f of files) walks.push(JSON.parse(await readFile(join(Measure, 'walks', f), 'utf8')));
const profiles = {};
for (const w of walks) { const p = join(Measure, 'walks', `${w.label}.profile.json`); if (existsSync(p)) profiles[w.label] = JSON.parse(await readFile(p, 'utf8')); }
out.push('### Live 90 s walks (rAF intervals; engine trace on; Chrome trace where marked)', '');
table(['run', 'tier', 'CDP trace', 'ready s', 'frames', 'median', 'p99', 'max', '>33 ms', '>50 ms', '>100 ms', 'dropped vsyncs', 'engine long (>33.3)', 'regions crossed', 'metres', 'heap before→after MB'],
  walks.map((w) => [w.label, w.tier, w.cdp ? 'yes' : 'no', f1(w.readySeconds), w.summary.frames, f1(w.summary.medianMs), f1(w.summary.p99Ms), f1(w.summary.maxMs), w.summary.over33, w.summary.over50, w.summary.over100, w.summary.droppedVsyncs, w.engineLong, (w.regions ?? []).map((r) => r.to ?? 'none').join('→'), Math.round(w.summary.distanceM), `${w.heapMB.before.toFixed(0)}→${w.heapMB.after.toFixed(0)}`]));

out.push('### GC, compile and main-thread totals over the 90 s walk window (Chrome trace runs)', '');
table(['run', 'main busy ms', 'tasks', 'tasks >50 ms', 'GC pauses (main)', 'GC total ms', 'GC max ms', 'major / minor', 'GC on workers ms (max)', 'V8 compile main ms', 'Dawn compile events (top)', 'pipeline-create sampled ms (main)', 'DroppedFrame events'],
  walks.filter((w) => w.totals).map((w) => { const t = w.totals; return [w.label, t.mainThread.busyMs, t.mainThread.tasks, `${t.mainThread.tasksOver50} (${t.mainThread.tasksOver50Ms} ms)`, t.gc.mainPauses, t.gc.mainTotalMs, t.gc.mainMaxMs, `${t.gc.mainMajor} / ${t.gc.mainMinor}`, `${t.gc.otherThreadsMs} (${t.gc.otherThreadsMaxMs})`, `${t.compile.v8MainMs} (${t.compile.v8MainCount})`, t.compile.dawn.slice(0, 3).map((d) => `${d.name} ${d.count}× ${d.ms} ms (max ${d.maxMs})`).join('; ') || 'none', t.compile.pipelineCreateSampledMainMs, t.droppedFrameEvents]; }));

out.push('### Main-thread tasks over 50 ms in the walks, with their top functions (Chrome trace runs)', '');
table(['run', 'walk s', 'task ms', 'top self (ms)', 'top inclusive below the frame loop (ms)'],
  walks.filter((w) => w.totals).flatMap((w) => [...w.totals.mainThread.longTasks].sort((a, b) => a.atS - b.atS).map((t) => [w.label, f2(t.atS), f1(t.ms), t.topSelf.join('; ') || '— (no JS samples)', t.topInclusive.filter((x) => !/onAnimationFrame|^frame |tracedFrame|drawFrame|drawScene/.test(x)).slice(0, 3).join('; ') || '—'])));

const freezeHead = ['run', 't s', 'rAF ms', 'x, z (y)', 'engine: frame / render ms', 'engine cause', 'engine detail', 'CDP: longest task / main busy / GC ms', 'CDP top self (ms)', 'CDP GPU process'];
const freezeRow = (w, s) => [w.label, f2(s.atS), f1(s.ms), `${s.x}, ${s.z} (${s.y})`, s.engine ? `${s.engine.frameMs} / ${s.engine.renderMs}` : '—', s.engine?.cause ?? '— (no engine long frame: frame() under 33.3 ms)', s.engine ? [...s.engine.spans.slice(0, 2), s.engine.gpu.programsAdded ? `+${s.engine.gpu.programsAdded} programs` : '', s.engine.gpu.geometriesAdded ? `+${s.engine.gpu.geometriesAdded} geometries` : '', `draws ${s.engine.gpu.drawCalls}`, s.engine.heapDeltaMB ? `heap ${s.engine.heapDeltaMB} MB` : ''].filter(Boolean).join('; ') : '', s.cdp ? `${s.cdp.longestTaskMs} / ${s.cdp.mainBusyMs} / ${s.cdp.gcMs}` : 'no CDP trace', s.cdp ? s.cdp.topSelf.slice(0, 3).join('; ') : '—', s.cdp ? [`GPU main busy ${s.cdp.gpuMainBusyMs}`, s.cdp.syncPipelines?.count ? `${s.cdp.syncPipelines.count} sync pipelines ${s.cdp.syncPipelines.ms} ms` : '', ...s.cdp.gpuProcess.slice(0, 1)].filter(Boolean).join('; ') : '—'];
out.push('<!-- freeze-big -->', '### Every walk frame over 34 ms (two or more vsyncs missed)', '');
table(freezeHead, walks.flatMap((w) => w.slow.filter((s) => s.ms > 34).map((s) => freezeRow(w, s))));
out.push('<!-- freeze-33 -->', '### Frames of 33.3–33.4 ms (one vsync missed), grouped per run and 10 s of walk', '');
table(['run', 'walk s', 'frames', 'x range', 'z range', 'with an engine long frame (cause)', 'CDP: rAF callback per frame and GPU main busy in that 10 s'],
  walks.flatMap((w) => {
    const groups = new Map();
    for (const s of w.slow.filter((s) => s.ms <= 34)) { const k = Math.floor(s.atS / 10) * 10; (groups.get(k) ?? groups.set(k, []).get(k)).push(s); }
    const prof = profiles[w.label];
    return [...groups].sort((a, b) => a[0] - b[0]).map(([k, list]) => {
      const xs = list.map((s) => s.x), zs = list.map((s) => s.z);
      const causes = list.filter((s) => s.engine).map((s) => s.engine.causeName);
      const b = prof?.buckets.find((x) => x.s === k);
      return [w.label, `${k}–${k + 10}`, list.length, `${Math.min(...xs)}–${Math.max(...xs)}`, `${Math.min(...zs)}–${Math.max(...zs)}`, causes.length ? `${causes.length} (${[...new Set(causes)].join(', ')})` : '0', b ? `p90 ${b.p90Ms} ms, ${b.over16} callbacks over 16.7 ms; GPU main ${b.gpuMainBusyMs} ms` : '—'];
    });
  }));
await writeFile(join(Measure, 'freeze-table-all.md'), ['# Every walk frame over 33.3 ms (all runs)', '', `| ${freezeHead.join(' | ')} |`, `|${freezeHead.map(() => '---').join('|')}|`, ...walks.flatMap((w) => w.slow.map((s) => `| ${freezeRow(w, s).join(' | ')} |`)), ''].join('\n'));

// --- tier-switch traces ---
out.push('<!-- switch -->', '### Tier switches under a Chrome trace', '');
const sw = [];
for (const d of ['switch', 'switch-early']) {
  const p = join(Measure, d, 'switch.analysis.json');
  if (existsSync(p)) for (const x of JSON.parse(await readFile(p, 'utf8')).switches) sw.push({ d, ...x });
}
table(['trace', 'switch to', 'stall ms (sum of slow rAF)', 'slow intervals', 'main top self in the longest', 'Dawn sync pipelines in window', 'Dawn compile events (ms)', 'GPU main busy ms'],
  sw.map((x) => [x.d === 'switch' ? 'after settle' : '10 s after ready', x.to, x.stallMs, x.slow.filter((s) => s.ms > 40).map((s) => `${s.ms}@${s.atS}s`).join(', '), [...x.slow].sort((a, b) => b.ms - a.ms)[0]?.cdp.topSelf.slice(0, 3).join('; ') ?? '—', `${x.window.syncPipelines.count} (${x.window.syncPipelines.ms} ms)`, `${x.window.dawnCompile.count} (${x.window.dawnCompile.ms})`, x.window.gpuMainBusyMs]));

// --- WebGPU calls per frame ---
const callsPath = join(Measure, 'views', 'webgpu-calls-high.json');
if (existsSync(callsPath)) {
  const calls = JSON.parse(await readFile(callsPath, 'utf8'));
  out.push('<!-- calls -->', '### WebGPU calls per frame, high, 1920×1080 (60 live frames, prototypes wrapped)', '');
  table(['spot', 'region', 'draws', 'triangles', 'writeBuffer calls', 'writeBuffer MB', 'of it 4–64 kB writes', 'setBindGroup', 'setVertexBuffer', 'setPipeline', 'render passes', 'submits', 'creates (pipelines, bind groups, buffers)'],
    calls.map((c) => [c.spot, c.region ?? 'none', c.draws, k(c.triangles), c.perFrame.writeBuffer, (c.perFrame.writeBufferBytes / 1048576).toFixed(2), `${c.histogram['<=64KB']?.calls ?? 0} calls, ${((c.histogram['<=64KB']?.kB ?? 0) / 1024).toFixed(2)} MB`, c.perFrame.setBindGroup, c.perFrame.setVertexBuffer, c.perFrame.setPipeline, c.perFrame.beginRenderPass, c.perFrame.submit, `${c.perFrame.createRenderPipeline ?? 0}, ${c.perFrame.createBindGroup ?? 0}, ${c.perFrame.createBuffer ?? 0}`]));
}

// --- harness ---
const harnessPath = join(Measure, 'perf-fallen', 'perf.json');
if (existsSync(harnessPath)) {
  const h = JSON.parse(await readFile(harnessPath, 'utf8'));
  out.push('<!-- harness -->', '### Step 1: `pnpm perf` on fallen-star-walk as it is (minified build, 1920×1080 frame cases, 1280×720 walk)', '');
  table(['tier', 'ms/frame (pipelined)', 'CPU ms', 'draws', 'triangles', 'JS heap', 'GPU timestamp pass sum', 'top 3 passes'],
    h.frame.map((f) => [f.tier, f2(f.msPerFrame), f2(f.cpuMs), f.drawCalls, k(f.triangles), `${(f.jsHeapUsedSize / 1048576).toFixed(0)} MB`, f1(f.gpu?.renderMs), f.gpu?.passes.slice(0, 3).map((p) => `${p.name} ${f2(p.ms)}`).join('; ')]));
  const w = h.walk;
  table(['walk', 'frames', 'median', 'p99', 'max', '>33.3 ms', 'metres', 'scatter grows', 'tiles baked', 'engine trace'],
    [[`${w.mode} 60 s, high`, w.sampledFrames, f1(w.medianMs), f1(w.p99Ms), f1(w.maxMs), w.countOver33_3, f1(w.distanceMetres), w.streaming?.scatterBatchGrows, w.streaming?.bakedTiles, (w.trace ?? '').split('\n').slice(0, 3).join(' / ')]]);
}

await writeFile(join(Measure, 'tables.md'), out.join('\n'));
console.log(`tables.md: ${out.length} lines`);
