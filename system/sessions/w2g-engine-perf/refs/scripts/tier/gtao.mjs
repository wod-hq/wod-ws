// Problem 2 probe: does a plain DPR change (no tier switch) rebuild the GTAO quad? At high: DPR 1 then back to 2, then
// switch to medium; node builds per step with the render object's context state, call depth and size.
// Usage: I76_BUILD=<dir> node gtao.mjs
import { Scenario, launch, navigate, sleep, startPreview, stopPreview } from './common.mjs';
const preview = await startPreview();
const browser = await launch();
try {
  const page = await (await browser.newContext({ viewport: { width: 1512, height: 982 }, deviceScaleFactor: 2 })).newPage();
  await page.addInitScript(() => {
    window.__ao = [];
    const w = setInterval(() => {
      const e = window.__engine?.engine; if (!e?.renderer?.debug) return; clearInterval(w);
      const prev = e.renderer.debug.onNodeBuilderCreated;
      e.renderer.debug.onNodeBuilderCreated = (builder, ro) => {
        const m = ro?.material ?? builder?.material;
        if (m?.name === 'GTAO' || ro?.object?.name === 'AO') window.__ao.push(`t ${performance.now().toFixed(0)} depth ${e.renderer._callDepth} ctx ${ro?.context?.id} rt ${e.renderer.getRenderTarget()?.width}x${e.renderer.getRenderTarget()?.height} mat ${m?.id} stack ${new Error().stack.split('\n').slice(3, 30).map((l) => l.trim().replace(/^at /, '').replace(/ \(.*/, '')).join('<')}`);
        prev?.(builder, ro);
      };
    }, 1);
  });
  await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario });
  await page.evaluate(async () => {
    const g = window.__game, b = window.__engine, e = b.engine;
    if (e.quality !== 'high') b.setQuality('high');
    await g.teleport(150, 1240);
    await g.systems.terrain.settled(60_000);
    await e.systems.find((s) => s.name === 'zone-streaming')?.settled?.(60_000);
    const st = { names: [] };
    e.renderer.debug.onNodeBuilderCreated = (builder, ro) => {
      const m = ro?.material ?? builder?.material, o = ro?.object;
      st.names.push(`${o?.name || o?.type} | ${m?.name || m?.type} | ctx ${ro?.context?.id} ${ro?.context?.stateKey} depth ${e.renderer._callDepth ?? '?'} key ${ro?.initialCacheKey} rt ${e.renderer.getRenderTarget()?.width}x${e.renderer.getRenderTarget()?.height}`);
    };
    window.__st = st;
    window.__chains = () => [...e.systems.find((s) => s.name === 'render-pipeline').chains.entries()].map(([k, c]) => `${k} aoRT ${c.aoNode?._aoRenderTarget?.width}x${c.aoNode?._aoRenderTarget?.height}`).join(' ; ');
  });
  await sleep(3000);
  console.log('load-time GTAO builds:'); for (const l of await page.evaluate(() => window.__ao)) console.log('   ', l);
  const step = async (label, fn) => {
    const out = await page.evaluate(async (fn) => {
      const b = window.__engine, e = b.engine; window.__st.names = [];
      new Function('b', 'e', fn)(b, e);
      const t0 = performance.now(); while (performance.now() < t0 + 1500) await new Promise((r) => requestAnimationFrame(r));
      return { names: window.__st.names.slice(0, 12), n: window.__st.names.length, chains: window.__chains(), buffer: `${e.renderer.domElement.width}x${e.renderer.domElement.height}` };
    }, fn);
    console.log(`${label}: builds ${out.n} buffer ${out.buffer} | ${out.chains}`); for (const n of out.names) console.log('   ', n);
  };
  await step('render medium chain at high', "const pl = e.systems.find((s) => s.name === 'render-pipeline'); pl.chains.get('ao|bloom|fxaa').output.render()");
  await step('render it again', "const pl = e.systems.find((s) => s.name === 'render-pipeline'); pl.chains.get('ao|bloom|fxaa').output.render()");
  await step('high dpr1', "e.renderer.setPixelRatio(1); e.renderer.setSize(e.canvas.clientWidth, e.canvas.clientHeight, false); e.events.emit('resize', {})");
  await step('high dpr2', 'e.resize()');
  await step('to medium', "b.setQuality('medium')");
  console.log('switch GTAO builds:'); for (const l of await page.evaluate(() => window.__ao.slice(-2))) console.log('   ', l);
} finally {
  await browser.close();
  await stopPreview(preview);
}
