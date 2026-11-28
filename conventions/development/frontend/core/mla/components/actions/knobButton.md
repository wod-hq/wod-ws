# KnobButton

*Last updated: 2026-11-27*

> A pill-shaped switch whose round knob is the action — the track shows the state, the knob is what you press.
> Kind → [control](../../constructs/visual/control.md). Built in `fe-harvest` (`src/admin/harvestConsole/KnobButton.vue`)
> until the fe SDK extracts it (fe backlog, `KnobButton`).

## Reach for it when

- must reach for it when one control shows a state and offers its one action — a source on or off, a run idle or
  running
- should stack two of them when the second depends on the first, the dependent one below (a source switch over its
  run switch)

---

## Instead of

| Reach for | When |
|---|---|
| `SwitchInput` | the on/off value is the whole story and needs no state words |
| [Button](button.md) | the command leaves no state to show |

---

## Values

### States

The track and the knob each say one thing (developer, 2026-11-27, SCFD source header, mock "B · solid" picked).

- must light the track only while its switch is on — `border-primary/45 bg-primary/16 text-primary-soft-foreground`
- must leave the track plain while off — `border-border bg-transparent text-muted-foreground`, the same for an idle
  run that is due
- must dim a disabled switch further than off — `opacity-35 grayscale` on the whole control, its knob in the plain
  `off` tone
- must light the knob solid (`bg-primary text-primary-foreground`) when pressing it starts something — turning a
  source on, a run now
- must keep the knob soft (`bg-primary/30 text-primary`) while it turns a lit switch off, and `stop`-toned on a run
- must disable, not only plain, a switch whose action its parent blocks — the run switch while the source is off
- must keep the knob's icon in every tone; only the loading spinner replaces it

### Words

- must centre the words in the track's free space beside the knob — `ps-[46px] pe-3.5` with the knob at the start,
  mirrored at the end — even though two stacked switches with knobs on opposite sides then sit 32 px apart
- must not centre the words on the track's midline to line stacked switches up — tried 2026-11-27 as a
  three-column grid and reverted the same day (developer: "centering text like that looks ugly too")
