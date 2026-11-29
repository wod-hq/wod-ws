// Finds a walkable 90 s route across two pockets: stepped frames (fast), steering as walk.mjs, stuck detection.
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { FullHD, Measure, Scenario, launch, navigate, startPreview, stopPreview } from './common.mjs';

const Routes = process.argv[2] === 'spawn' ? {
  'A-v1-straight': { start: [150, 1240], wps: [[200, 1168], [262, 1082], [322, 1002], [368, 942], [450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070]] },
  'A-v2-east': { start: [150, 1240], wps: [[200, 1168], [250, 1100], [280, 1060], [310, 1030], [340, 990], [368, 942], [450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070]] },
  'A-v3-west': { start: [150, 1240], wps: [[200, 1168], [262, 1082], [275, 1040], [300, 1010], [322, 1002], [368, 942], [450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070]] },
} : {
  'C-x6-P-x7-E': { start: [600, 575], wps: [[700, 568], [800, 566], [872, 564], [912, 574], [950, 582], [1030, 595], [1112, 608], [1100, 700], [1090, 760], [1058, 860], [1012, 982], [930, 1030], [850, 1070]] },
  'B-x3-E-x4-C': { start: [368, 942], wps: [[450, 950], [505, 968], [580, 995], [650, 1028], [750, 1050], [850, 1070], [772, 930], [728, 838], [690, 750], [640, 600]] },
};

const preview = await startPreview();
const browser = await launch();
const results = {};
try {
  const context = await browser.newContext({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await navigate(page, preview.base, { debug: '1', autostart: '1', scenario: Scenario });
  for (const [name, route] of Object.entries(Routes)) {
    results[name] = await page.evaluate(async ({ route }) => {
      const g = window.__game, b = window.__engine, e = b.engine;
      b.resume();
      await g.teleport(route.start[0], route.start[1]);
      const p = g.game.player.state;
      const rc = e.systems.find((s) => s.name === 'region-culling');
      e.stop();
      g.input.inject('move', { x: 0, y: 1 });
      let wp = 0;
      const track = [];
      const regions = [];
      let last = null;
      let check = { f: 0, x: p.position.x, z: p.position.z };
      let stuckAt = null;
      for (let f = 0; f < 90 * 60; f++) {
        const pos = p.position;
        while (wp < route.wps.length && Math.hypot(route.wps[wp][0] - pos.x, route.wps[wp][1] - pos.z) < 6) wp++;
        if (wp >= route.wps.length) break;
        p.yaw = Math.atan2(-(route.wps[wp][0] - pos.x), -(route.wps[wp][1] - pos.z));
        e.frame(1 / 60);
        const r = rc?.current?.id ?? null;
        if (r !== last) { regions.push([f, r]); last = r; }
        if (f % 300 === 0) track.push([f / 60, Math.round(pos.x), Math.round(pos.y), Math.round(pos.z), wp]);
        if (f - check.f >= 180) {
          if (Math.hypot(pos.x - check.x, pos.z - check.z) < 2) { stuckAt = { s: f / 60, x: pos.x, z: pos.z, wp }; break; }
          check = { f, x: pos.x, z: pos.z };
        }
      }
      g.input.inject('move', null);
      b.resume();
      return { wp, of: route.wps.length, final: { ...p.position }, regions, stuckAt, track };
    }, { route });
    console.log(name, JSON.stringify({ wp: results[name].wp, of: results[name].of, stuckAt: results[name].stuckAt, regions: results[name].regions }));
  }
} finally {
  await browser.close();
  await stopPreview(preview);
}
await writeFile(join(Measure, `route-probe${process.argv[2] ? '-' + process.argv[2] : ''}.json`), JSON.stringify(results, null, 1));
