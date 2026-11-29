// GPU after submit at the four Stillwater views on `high`, 1512x982 DPR 2 (a 3024x1964 buffer): with the live loop
// stopped, `frame()` then `gpuIdle()`, 40 times per view; medians of CPU inside frame() and GPU from submit to done.
// Usage: I76_BUILD=<dir> node gpu.mjs <out.json>
import { writeFile } from 'node:fs/promises';
import { Scenario, launch, loadAverage, navigate, startPreview, stopPreview } from './common.mjs';

const Views = [
  { id: 'spawn', at: [150, 1240], yaw: -0.6166 },
  { id: 'pocket-tarn', at: [640, 600], look: [468, 465] },
  { id: 'pass-throat', at: [262, 1082], look: [368, 942] },
  { id: 'sightline-crown', at: [1078, 79], look: [1150, 580] },
];
const Tiers = (process.env.TIERS ?? 'high,medium').split(',');
const Variants = (process.env.VARIANTS ?? 'base,noShadow,tinyScene').split(',');
const Only = process.env.VIEWS?.split(',');
const loadBefore = loadAverage();
const preview = await startPreview();
const browser = await launch();
const rows = [];
try {
  const page = await (await browser.newContext({ viewport: { width: 1512, height: 982 }, deviceScaleFactor: 2 })).newPage();
  const readySeconds = await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario });
  await page.evaluate(() => { const b = window.__engine; if (b.engine.quality !== 'high') b.setQuality('high'); });
  for (const spot of Views.filter((v) => !Only || Only.includes(v.id))) for (const tier of Tiers) for (const variant of Variants) {
    const row = await page.evaluate(async ({ spot, tier, variant }) => {
      const g = window.__game, b = window.__engine, e = b.engine;
      b.resume();
      if (e.quality !== tier) b.setQuality(tier);
      await g.teleport(spot.at[0], spot.at[1]);
      const p = g.systems.player.state;
      if (spot.look) { const [x, z] = spot.look; g.lookAt(x, g.systems.terrain.heightAt(x, z) + 4, z); } else { p.yaw = spot.yaw; p.pitch = 0; }
      await g.systems.terrain.settled(60_000);
      await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
      await new Promise((r) => setTimeout(r, 1500));
      const pl = e.systems.find((s) => s.name === 'render-pipeline'), env = e.systems.find((s) => s.name === 'environment');
      if (variant === 'noShadow') env.csm.setLiveCascades(0);
      if (variant === 'tinyScene') pl.scenePass.setResolutionScale(0.05);
      b.step(1);
      await b.gpuIdle();
      const cpu = [], gpu = [];
      for (let i = 0; i < 40; i++) {
        const t0 = performance.now();
        e.frame(1 / 60);
        const t1 = performance.now();
        await b.gpuIdle();
        cpu.push(t1 - t0);
        gpu.push(performance.now() - t1);
      }
      if (variant === 'noShadow') env.csm.setLiveCascades(e.qualitySettings.shadowCascades);
      if (variant === 'tinyScene') pl.applyScale();
      b.resume();
      const med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1];
      return { view: spot.id, tier, variant, buffer: `${e.renderer.domElement.width}x${e.renderer.domElement.height}`, internal: JSON.stringify(pl.features.internalSize), draws: e.renderer.info.render.drawCalls, cpuMs: +med(cpu).toFixed(2), gpuAfterSubmitMs: +med(gpu).toFixed(2) };
    }, { spot, tier, variant });
    console.log(JSON.stringify(row));
    rows.push(row);
  }
  await writeFile(process.argv[2], JSON.stringify({ build: process.env.I76_BUILD, readySeconds, loadBefore, loadAfter: loadAverage(), rows }, null, 1));
  console.log(`ready ${readySeconds.toFixed(2)} s; load ${loadBefore} -> ${loadAverage()}`);
} finally {
  await browser.close();
  await stopPreview(preview);
}
