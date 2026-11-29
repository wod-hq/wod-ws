
import { renderSound } from '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.engine/engineering/codebase/wow-two-games-engine/src/audio/Render.ts'
import { ARENA_SOUNDS } from '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.play/engineering/codebase/play.frontend-services/apps/web/src/game/audio/ArenaSounds'
import { AlarmSound } from '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.play/engineering/codebase/play.frontend-services/apps/web/src/game/audio/AlarmSound'
import { PROP_SOUNDS } from '/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws/workbench/wow-two-games/wow-two-games.play/engineering/codebase/play.frontend-services/apps/web/src/game/audio/PropSounds'
{
  const all = [...ARENA_SOUNDS, AlarmSound, ...PROP_SOUNDS]
  const rows: [string, number, number][] = []
  let total = 0
  for (const r of all) { const t = performance.now(); renderSound(r, 48000, 1); const ms = performance.now() - t; total += ms; rows.push([r.id, r.duration, ms]) }
  rows.sort((a, b) => b[2] - a[2])
  console.log(`count ${all.length} total ${total.toFixed(0)} ms`)
  for (const [id, d, ms] of rows.slice(0, 15)) console.log(`${ms.toFixed(1).padStart(7)} ms  ${d.toFixed(2)} s  ${id}`)
}
