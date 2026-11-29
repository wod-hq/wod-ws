// A live quality-tier switch under a Chrome trace: fresh browser, Stillwater at high, settle, then high -> medium
// (15 s) and medium -> high (10 s), with rAF intervals, the engine's long frames and the CDP trace.
// Usage: node switch.mjs
import { createWriteStream } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Measure, Scenario, launch, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const early = process.argv.includes('--early');
const out = join(Measure, early ? 'switch-early' : 'switch');
await mkdir(out, { recursive: true });
const Categories = ['devtools.timeline', 'v8.gc', 'disabled-by-default-devtools.timeline.frame', 'disabled-by-default-v8.compile', 'gpu',
  'disabled-by-default-devtools.timeline', 'disabled-by-default-v8.cpu_profiler', 'v8.execute', 'blink.user_timing', 'gpu.dawn'];

const preview = await startPreview();
const browser = await launch();
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const readySeconds = await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario, trace: '1' });
  // --early repeats views.mjs: the switch 10 s after ready, no settle wait, trace on from ready.
  if (!early) {
    await page.evaluate(async () => {
      const g = window.__game, e = window.__engine.engine;
      await g.systems.terrain.settled(60_000);
      await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
    });
    await sleep(3000);
  }
  const cdp = await browser.newBrowserCDPSession();
  const file = join(out, 'switch.trace.json');
  const stream = createWriteStream(file);
  stream.write('[\n');
  let first = true;
  cdp.on('Tracing.dataCollected', ({ value }) => { for (const ev of value) { stream.write((first ? '' : ',\n') + JSON.stringify(ev)); first = false; } });
  const complete = new Promise((r) => cdp.once('Tracing.tracingComplete', r));
  await cdp.send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { recordMode: 'recordAsMuchAsPossible', traceBufferSizeInKb: 1_000_000, includedCategories: Categories } });
  await sleep(early ? 10_000 : 500);
  const result = await page.evaluate(async () => {
    const b = window.__engine;
    const runs = [];
    for (const [tier, ms] of [['medium', 15_000], ['high', 10_000]]) {
      b.trace.enable({ longFrameMs: 33.3, keep: 500, console: false });
      b.trace.clear();
      console.timeStamp(`switch-${tier}`);
      const t0 = performance.now();
      b.setQuality(tier);
      const callMs = performance.now() - t0;
      const intervals = [];
      let last = t0;
      while (performance.now() < t0 + ms) {
        const t = await new Promise((r) => requestAnimationFrame(r));
        intervals.push([t - t0, t - last]);
        last = t;
      }
      runs.push({ tier, t0, callMs, intervals, long: b.trace.longFrames(), report: b.trace.report() });
    }
    return runs;
  });
  await cdp.send('Tracing.end');
  const done = await complete;
  await new Promise((r) => stream.end('\n]\n', r));
  await writeFile(join(out, 'switch.json'), JSON.stringify({ readySeconds, runs: result, dataLossOccurred: done.dataLossOccurred ?? null }));
  for (const r of result) {
    const big = r.intervals.filter(([, ms]) => ms > 33.3).map(([at, ms]) => `${(at / 1000).toFixed(2)}s:${ms.toFixed(0)}`);
    console.log(`switch to ${r.tier}: call ${r.callMs.toFixed(1)} ms; slow rAF intervals ${big.join(' ')}`);
    console.log(r.report);
  }
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
}
