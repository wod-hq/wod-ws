// Counts WebGPU API calls per frame (writeBuffer calls and bytes, bind groups, vertex buffers, draws, submits,
// creations) at high, 1920x1080, at the spawn and at pass-x3, as scratchpad/measure/scripts/webgpu-calls.mjs; adds the
// node builds of the counted frames. Usage: BUILD=before|after node calls.mjs
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Label, Out, Scenario, countNodeBuilds, launch, loadAverage, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const Spots = [
  { id: 'spawn', at: [150, 1240], yaw: -0.6166 },
  { id: 'pass-x3', at: [530, 978], look: [650, 1028] },
];
const preview = await startPreview();
const browser = await launch();
const rows = [];
const load = { start: loadAverage() };
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario });
  const tier = await page.evaluate(() => {
    const b = window.__engine;
    if (b.engine.quality !== 'high') b.setQuality('high');
    return b.engine.quality;
  });
  await countNodeBuilds(page);
  for (const spot of Spots) {
    const row = await page.evaluate(async (spot) => {
      const g = window.__game, b = window.__engine, e = b.engine;
      b.resume();
      await g.teleport(spot.at[0], spot.at[1]);
      const p = g.systems.player.state;
      if (spot.look) { const [x, z] = spot.look; g.lookAt(x, g.systems.terrain.heightAt(x, z) + 4, z); } else { p.yaw = spot.yaw; p.pitch = 0; }
      await g.systems.terrain.settled(60_000);
      await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
      await new Promise((r) => setTimeout(r, 1500));
      const counts = {};
      const restore = [];
      const wrap = (proto, name, bytes) => {
        const original = proto[name];
        proto[name] = function (...args) {
          counts[name] = (counts[name] ?? 0) + 1;
          if (bytes) counts[`${name}Bytes`] = (counts[`${name}Bytes`] ?? 0) + bytes(args);
          return original.apply(this, args);
        };
        restore.push(() => { proto[name] = original; });
      };
      const size = (args) => { const d = args[2]; const n = args[4] ?? (d.byteLength - (args[3] ?? 0) * (d.BYTES_PER_ELEMENT ?? 1)); return (args[4] !== undefined ? n * (d.BYTES_PER_ELEMENT ?? 1) : n); };
      wrap(GPUQueue.prototype, 'writeBuffer', size);
      const hist = {};
      const big = new Map();
      { const inner = GPUQueue.prototype.writeBuffer; GPUQueue.prototype.writeBuffer = function (...args) { const n = size(args); const k = n <= 256 ? '<=256B' : n <= 4096 ? '<=4KB' : n <= 65536 ? '<=64KB' : n <= 1048576 ? '<=1MB' : '>1MB'; const h = (hist[k] ??= { calls: 0, bytes: 0 }); h.calls++; h.bytes += n; { const key = `${(args[0].label || 'unlabelled').replace(/\d+/g, '#')} ${k}`; const v = big.get(key) ?? [0, 0]; v[0] += 1; v[1] += n; big.set(key, v); } return inner.apply(this, args); }; restore.push(() => { GPUQueue.prototype.writeBuffer = inner; }); }
      wrap(GPUQueue.prototype, 'writeTexture');
      wrap(GPUQueue.prototype, 'submit');
      wrap(GPUDevice.prototype, 'createBindGroup');
      wrap(GPUDevice.prototype, 'createBuffer');
      wrap(GPUDevice.prototype, 'createRenderPipeline');
      wrap(GPUDevice.prototype, 'createShaderModule');
      wrap(GPUDevice.prototype, 'createTexture');
      wrap(GPUDevice.prototype, 'createCommandEncoder');
      wrap(GPURenderPassEncoder.prototype, 'setBindGroup');
      wrap(GPURenderPassEncoder.prototype, 'setPipeline');
      wrap(GPURenderPassEncoder.prototype, 'setVertexBuffer');
      wrap(GPURenderPassEncoder.prototype, 'draw');
      wrap(GPURenderPassEncoder.prototype, 'drawIndexed');
      wrap(GPUCommandEncoder.prototype, 'beginRenderPass');
      const builds0 = window.__nodeBuilds.total;
      const frames = 60;
      const t0 = performance.now();
      for (let i = 0; i < frames; i++) await new Promise((r) => requestAnimationFrame(r));
      const ms = performance.now() - t0;
      for (const r of restore) r();
      const per = Object.fromEntries(Object.entries(counts).map(([k, v]) => [k, +(v / frames).toFixed(1)]));
      const rc = e.systems.find((s) => s.name === 'region-culling');
      const histogram = Object.fromEntries(Object.entries(hist).map(([k, v]) => [k, { calls: +(v.calls / frames).toFixed(1), kB: +(v.bytes / frames / 1024).toFixed(0) }]));
      const largest = [...big].sort((a, b) => b[1][0] - a[1][0]).slice(0, 14).map(([k, v]) => `${k}: ${(v[0] / frames).toFixed(1)} calls, ${(v[1] / frames / 1024).toFixed(1)} kB/frame`);
      return {
        spot: spot.id, region: rc?.current?.id ?? null, frames, msPerFrame: ms / frames,
        draws: e.renderer.info.render.drawCalls, triangles: e.renderer.info.render.triangles,
        writeBufferMBPerFrame: +((counts.writeBufferBytes ?? 0) / frames / 1048576).toFixed(3),
        nodeBuilds: window.__nodeBuilds.total - builds0,
        perFrame: per, histogram, largest,
      };
    }, spot);
    console.log(JSON.stringify(row));
    rows.push(row);
    await sleep(500);
  }
  load.end = loadAverage();
  await writeFile(join(Out, `calls-${Label}.json`), JSON.stringify({ build: Label, tier, load, errors, rows }, null, 1));
  console.log(`tier ${tier} · load ${load.start} → ${load.end} · errors ${errors.length}`);
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
}
