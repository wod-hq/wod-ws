# HeatmapCalendarGrid

*Last updated: 2026-11-28*

> The day grid — one column per week from `from` to `to`, each day a button the caller fills.
> What a display is → [display](../../constructs/visual/display.md).

## Reach for it when

- must show per-day activity over a range at once — commits, streaks, sessions, deployments
- must pass `cells`, one `{ date, tone?, level?, mark?, split?, label }` per active day; the caller computes every one
- should bound the range with `from` and `to`; omitted, it runs the year up to `today`

---

## Instead of

| Reach for | When |
|---|---|
| [EventCalendarViewer](eventCalendarViewer.md) | the days hold events the reader reads and opens |
| [Sparkline](sparkline.md) | the series is a line rather than a per-day grid |
| [GanttTimeline](ganttTimeline.md) | the marks span ranges rather than land on single days |

---

## Values

- must keep the domain rules in the caller: bucket counts into `level` 0–4 (`HeatmapCalendarGridLevels`), choose the `tone`, word the `label`
- must give every cell a `label`; it is the tooltip and the day's accessible name
- must set `mark` (`HeatmapCalendarGridMark`: `half` or `cross`) when tone carries meaning, so colour is never the only signal
- should use `split` for a mixed day — the second tone fills the lower-right half at the same level
- should build any key or legend from `HeatmapCalendarGridFills[tone][level]`; the grid draws none
- should listen to `select` (the day, or `null` when toggled off); pass `selected` to control the chosen day, omit it to let the grid keep it
- should pass `today` for a fixed clock or another zone, and `isLive` when today's ring should pulse
- should set `weekStart`, `monthLabels` and `weekdayLabels` only when the locale defaults are wrong
- should name the day group with `aria-label` when the default `Activity per day, {from} to {to}` does not fit
