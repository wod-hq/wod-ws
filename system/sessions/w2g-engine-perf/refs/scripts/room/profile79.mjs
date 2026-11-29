// Samples the main thread (CDP Profiler) from navigation to `ready` + 2 s, then names what ran inside each long task
// over 100 ms: the top functions by self time and by inclusive time of the samples in the task's window.
// Usage: BUILD=before|after node profile79.mjs [tag]
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Label, Out, Scenario, launch, loadAverage, sleep, startPreview, stopPreview } from './common.mjs';

const tag = process.argv[2] ?? 'p1';
const preview = await startPreview();
const browser = await launch();
const loadAvg = loadAverage();
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await page.addInitScript(() => {
    window.__p79 = { tasks: [], readyAt: null };
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__p79.tasks.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true });
    const w = setInterval(() => { const e = window.__engine?.engine; if (!e) return; clearInterval(w); void e.ready.then(() => { window.__p79.readyAt = performance.now(); }); }, 5);
  });
  const cdp = await context.newCDPSession(page);
  await cdp.send('Profiler.enable');
  await cdp.send('Profiler.setSamplingInterval', { interval: 200 });
  await cdp.send('Profiler.start');
  const url = new URL('/', preview.base);
  for (const [k, v] of Object.entries({ debug: '1', autostart: '1', scenario: Scenario })) url.searchParams.set(k, v);
  await page.goto(url.href, { waitUntil: 'domcontentloaded', timeout: 180_000 });
  await page.waitForFunction(() => window.__p79?.readyAt !== null, null, { timeout: 180_000, polling: 50 });
  await sleep(2000);
  const { profile } = await cdp.send('Profiler.stop');
  const { tasks, readyAt, origin } = await page.evaluate(() => ({ ...window.__p79, origin: performance.timeOrigin }));
  // Profile times are monotonic µs; map to page time through the first sample near navigation.
  const nodes = new Map(profile.nodes.map((n) => [n.id, n]));
  const parent = new Map();
  for (const n of profile.nodes) for (const c of n.children ?? []) parent.set(c, n.id);
  const name = (n) => `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').pop()}:${n.callFrame.lineNumber + 1}`;
  let t = profile.startTime;
  const samples = profile.samples.map((id, i) => { t += profile.timeDeltas[i]; return [t, id]; });
  // Navigation start in profile µs: the page's performance.now() is from timeOrigin; Profiler times share the monotonic
  // clock with the page's, so pageMs = (t - navStart) / 1000 where navStart = first sample minus its page offset; use
  // the long tasks to align instead: the profile's busiest window matches the longest task.
  const out = [];
  const longest = tasks.reduce((a, b) => (b[1] > a[1] ? b : a), [0, 0]);
  // Align: find the offset that puts the most samples inside the longest task (grid search over ±5 s in 5 ms steps).
  const busy = samples.filter(([, id]) => !['(idle)', '(program)', '(garbage collector)'].includes(nodes.get(id).callFrame.functionName));
  let best = { offset: 0, hits: -1 };
  const t0 = profile.startTime;
  for (let off = -2000; off <= 8000; off += 5) {
    const a = t0 + (longest[0] + off) * 1000, b = a + longest[1] * 1000;
    let hits = 0; for (const [ts] of busy) if (ts >= a && ts <= b) hits++;
    if (hits > best.hits) best = { offset: off, hits };
  }
  for (const [start, ms] of tasks.filter(([, ms]) => ms > 100)) {
    const a = t0 + (start + best.offset) * 1000, b = a + ms * 1000;
    const self = new Map(), incl = new Map();
    for (const [ts, id] of samples) {
      if (ts < a || ts > b) continue;
      const n = nodes.get(id); const k = name(n);
      self.set(k, (self.get(k) ?? 0) + 1);
      const seen = new Set();
      for (let p = id; p !== undefined; p = parent.get(p)) { const kk = name(nodes.get(p)); if (seen.has(kk)) continue; seen.add(kk); incl.set(kk, (incl.get(kk) ?? 0) + 1); }
    }
    const top = (m, n) => [...m].sort((x, y) => y[1] - x[1]).slice(0, n).map(([k, v]) => `${k} ${(v * 0.2).toFixed(0)}ms`);
    out.push({ start: +start.toFixed(0), ms: +ms.toFixed(0), self: top(self, 6), inclusive: top(incl, 30).filter((s) => !s.startsWith('(root)') && !s.startsWith('(program)')) });
  }
  await writeFile(join(Out, `profile79-${Label}-${tag}.json`), JSON.stringify({ readyAt, loadAvg, align: best, out }, null, 1));
  for (const o of out) console.log(`[${Label}/${tag}] task at ${o.start} ms, ${o.ms} ms · self: ${o.self.slice(0, 4).join('; ')} · incl: ${o.inclusive.slice(0, 14).join('; ')}`);
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
}
