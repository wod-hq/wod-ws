# BannerCard

*Last updated: 2026-11-27*

> The record's banner at the top of its detail page — who it is, how it is doing, and its state controls, in one card.
> What a display is → [display](../../constructs/visual/display.md). Built first as SCFD's `SourceHeader`
> (`fe-harvest` `src/admin/harvestConsole/SourceHeader.vue`); no SDK component yet.

## Reach for it when

- must open a record's detail page with it — a source, a pipeline, an organiser — above the page's tabs
- must hold three parts at most: identity, one trend or key figure, and the record's state controls
- should leave every other fact to the tabs and the content cards below it

---

## Instead of

| Reach for | When |
|---|---|
| [Card](card.md) | the box is content on the page, not the page's record |
| [MediaCard](mediaCard.md) | the record leads with a picture |
| [SectionHeading](sectionHeading.md) | the page is a list or a place, not one record |

---

## Values

### Parts

- must show identity as a 40px avatar (`rounded-xl`), the name in 18px semibold that truncates, and a muted state
  line under it
- must draw the trend as tall as the avatar (40px), its figure and the caption naming its window beside it —
  `1,901` · `last 7 days`
- must use [KnobButton](../actions/knobButton.md) switches for the controls — 42px high, 148px wide at least
  (120px under a 320px card), the dependent switch second
- must not spell a state the trend already shows — no "no harvest yet" or "not scheduled" words; a list page answers
  those by sort and filter (developer, 2026-11-27: "just chart is enough")

### Layout

The card lays itself out by its own width, through a container query on the card, never the viewport's breakpoints.

| Card width | Layout |
|---|---|
| under 34rem (544px) | stacked: identity, the trend under it, the controls stacked at the end across both rows |
| 34–48rem (544–768px) | one row: identity, the trend 32px after it, free space, the controls stacked |
| 48rem (768px) and up | the strip: one row, the controls side by side, 160px each |

- must keep the strip at 48rem — it fits from 688px with today's parts, and stays on the breakpoint anyway
  (developer, 2026-11-27)

### Padding

| Card width | Padding |
|---|---|
| under 20rem (320px) | 12px |
| under 30rem (480px) | 16px |
| 30–34rem, stacked | 24px |
| 34rem and up, one row | 16px top and bottom, 24px at the sides |

- must keep the sides at 24px from 480px, so the avatar lines up with the 24px content cards below
- must drop the top and bottom to 16px once the card is one row, so the banner stays short (developer, 2026-11-27:
  tried on tablets, then desktop — "it looks great now")
- must draw it as a `rounded-2xl` box with a border on `bg-card` — the same edge as the content cards
- padding table's row → [layout spacing](../../../../shapes/app/layout/spacing.md#values)

### Sticky

The page's head stays in view while its tab scrolls (developer, 2026-11-27).

| Device class | Stays in view |
|---|---|
| tablet, desktop | the banner card and the tabs, locked above the tab's own scroll region; the open tab's filters stick at the top of that region |
| phone, landscape phone included | the tabs and the filters, sticky — the banner scrolls away |

- must pick the rows by the served [device class](../../../../shapes/app/responsive/device-class.md) (`phone:`
  variants), never by width alone
- must never let a head row travel to its pin on tablet and desktop: the head sits outside the scroll region, and
  scrolling starts at the tab's content (developer, 2026-11-27: "it shouldn't change its position at all - page
  should start scroll in the posts part itself")
- must give the locked head no fill of its own — nothing scrolls under it, so a fill shows only as a strip
- must give the phone's sticky rows the page background, so rows never show through
- must keep every ancestor of the sticky block free of `overflow-hidden` →
  [position](../../../lla/constructs/tailwind/position.md)
