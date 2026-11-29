// Counts WebGPU API calls per frame (writeBuffer calls and bytes, bind groups, draws, submits, creations) at high,
// 1920x1080, at the spawn and at the walk's worst stretch (Weir Hollow exit, no region: everything draws).
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Measure, Scenario, launch, navigate, sleep, startPreview, stopPreview } from './common.mjs';

const Spots = [
  { id: 'spawn', at: [150, 1240], yaw: -0.6166 },
  { id: 'weir-exit-no-region', at: [481, 961], look: [650, 1028] },
  { id: 'pass-x3', at: [530, 978], look: [650, 1028] },
];
const out = join(Measure, 'views');
await mkdir(out, { recursive: true });
const preview = await startPreview();
const browser = await launch();
const rows = [];
try {
  const context = await browser.newContext({ viewport: FullHD, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario });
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
      // Size histogram of writeBuffer, with the GPU buffer's label and size for the large ones.
      const hist = {};
      const big = new Map();
      { const inner = GPUQueue.prototype.writeBuffer; GPUQueue.prototype.writeBuffer = function (...args) { const n = size(args); const k = n <= 256 ? '<=256B' : n <= 4096 ? '<=4KB' : n <= 65536 ? '<=64KB' : n <= 1048576 ? '<=1MB' : '>1MB'; const h = (hist[k] ??= { calls: 0, bytes: 0 }); h.calls++; h.bytes += n; if (n > 65536) { const key = `${args[0].label || 'unlabelled'} (${args[0].size} B buffer)`; big.set(key, (big.get(key) ?? 0) + n); } return inner.apply(this, args); }; restore.push(() => { GPUQueue.prototype.writeBuffer = inner; }); }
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
      const frames = 60;
      const t0 = performance.now();
      for (let i = 0; i < frames; i++) await new Promise((r) => requestAnimationFrame(r));
      const ms = performance.now() - t0;
      for (const r of restore) r();
      const per = Object.fromEntries(Object.entries(counts).map(([k, v]) => [k, +(v / frames).toFixed(1)]));
      const rc = e.systems.find((s) => s.name === 'region-culling');
      const histogram = Object.fromEntries(Object.entries(hist).map(([k, v]) => [k, { calls: +(v.calls / frames).toFixed(1), kB: +(v.bytes / frames / 1024).toFixed(0) }]));
      const largest = [...big].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `${k}: ${(v / frames / 1024).toFixed(0)} kB/frame`);
      return { histogram, largest, spot: spot.id, region: rc?.current?.id ?? null, frames, msPerFrame: ms / frames, draws: e.renderer.info.render.drawCalls, triangles: e.renderer.info.render.triangles, perFrame: per };
    }, spot);
    console.log(JSON.stringify(row));
    rows.push(row);
    await sleep(500);
  }
  await context.close();
} finally {
  await browser.close();
  await stopPreview(preview);
}
await writeFile(join(out, 'webgpu-calls-high.json'), JSON.stringify(rows, null, 1));
