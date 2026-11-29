// Pinned-clock captures at 1512x982 DPR 2 (a 3024x1964 buffer): per view and variant, the node clock (TSL `time`) and
// the weather's wind clock are pinned, so frame i of the run sees T0 + i/60 in every build; FRAMES frames are stepped
// with a fixed dt and the last one is captured. Variants may override quality keys, the anti-aliasing and TAAU fields.
// Usage: I76_BUILD=<dir> node pinned.mjs <out dir> <tier> <views> <variants json> [T0]
import { mkdir, writeFile, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { Scenario, launch, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const [outDir, tier, viewList, variantsFile, t0Arg = '200'] = process.argv.slice(2);
const T0 = Number(t0Arg);
const FRAMES = 240;
const Views = {
  spawn: { at: [150, 1240], yaw: -0.6166 },
  'pocket-tarn': { at: [640, 600], look: [468, 465] },
  'pass-throat': { at: [262, 1082], look: [368, 942] },
  'sightline-crown': { at: [1078, 79], look: [1150, 580] },
};
const variants = JSON.parse(await readFile(variantsFile, 'utf8'));
await mkdir(outDir, { recursive: true });
const preview = await startPreview();
const browser = await launch();
const log = [];
try {
  const context = await browser.newContext({ viewport: { width: 1512, height: 982 }, deviceScaleFactor: 2 });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 300)); });
  await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario });
  for (const viewId of viewList.split(',')) {
    await page.evaluate(async ({ tier, view }) => {
      const g = window.__game, b = window.__engine, e = b.engine;
      if (e.quality !== tier) b.setQuality(tier);
      b.resume();
      await g.teleport(view.at[0], view.at[1]);
      const p = g.systems.player.state;
      if (view.look) { const [x, z] = view.look; g.lookAt(x, g.systems.terrain.heightAt(x, z) + 4, z); } else { p.yaw = view.yaw; p.pitch = 0; }
      await g.systems.terrain.settled(60000);
      const zs = e.systems.find((s) => s.name === 'zone-streaming');
      if (zs?.settled) await zs.settled(60000);
      const nf = e.renderer._nodes.nodeFrame;
      window.__clock = { t: 0 };
      nf.update = function () { this.frameId++; this.deltaTime = 1 / 60; this.lastTime = performance.now(); this.time = window.__clock.t; };
    }, { tier, view: Views[viewId] });
    await sleep(2000);
    for (const variant of variants) {
      const info = await page.evaluate(async ({ variant, T0, FRAMES }) => {
        const g = window.__game, b = window.__engine, e = b.engine, pl = g.game.pipeline;
        const q = e.qualitySettings;
        const saved = { ...q };
        const savedAA = pl.antialias;
        for (const [k, v] of Object.entries(variant.quality ?? {})) q[k] = v;
        if (variant.antialias) pl.antialias = variant.antialias;
        e.resize();
        pl.build();
        const taau = (pl.chainNodes ?? []).find((n) => n.isTAAUNode);
        if (taau) for (const [k, v] of Object.entries(variant.taau ?? {})) taau[k] = v;
        const weather = e.systems.find((s) => s.name === 'weather');
        if (weather) weather.time = T0;
        const dither = weather?.materials?.temporalDither;
        const savedDither = dither?.value;
        if (dither && variant.dither !== undefined) dither.value = variant.dither;
        const realGlobals = weather?.materials;
        if (variant.nowind && realGlobals) { weather.materials = { ...realGlobals, windStrength: { value: 0 }, windTime: { value: 0 } }; realGlobals.windStrength.value = 0; }
        const hidden = [];
        if (variant.hideMaterial) e.scene.traverse((o) => { const m = o.material; if (o.visible && m && !Array.isArray(m) && m.name === variant.hideMaterial) { o.visible = false; hidden.push(o); } });
        b.step(1, 1 / 60);
        for (let i = 0; i < FRAMES; i++) {
          window.__clock.t = T0 + i / 60;
          e.frame(1 / 60);
          if (i % 30 === 29) await b.gpuIdle();
        }
        await b.gpuIdle();
        const out = { features: pl.features, cam: e.camera.position.toArray().map((v) => +v.toFixed(2)), taau: taau ? { currentFrameWeight: taau.currentFrameWeight } : null, weatherTime: weather?.time ?? null, dither: dither?.value ?? null, hidden: hidden.length };
        window.__restore = () => {
          for (const k of Object.keys(saved)) q[k] = saved[k];
          pl.antialias = savedAA;
          if (dither) dither.value = savedDither;
          if (realGlobals) weather.materials = realGlobals;
          for (const o of hidden) o.visible = true;
          e.resize();
          pl.build();
        };
        return out;
      }, { variant, T0, FRAMES });
      const name = `${tier}-${viewId}-${variant.name}`;
      await sleep(300);
      await page.screenshot({ path: join(outDir, `${name}.png`) });
      await page.evaluate(() => window.__restore());
      console.log(name, JSON.stringify(info));
      log.push({ name, ...info });
    }
  }
  if (errors.length) console.log('errors', errors.slice(0, 5));
  await writeFile(join(outDir, 'captures.json'), JSON.stringify({ T0, FRAMES, log, errors }, null, 1));
} finally {
  await browser.close();
  await stopPreview(preview);
}
