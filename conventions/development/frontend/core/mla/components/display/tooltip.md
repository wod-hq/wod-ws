# Tooltip

*Last updated: 2026-11-28*

> One short label on hover or focus — the smallest thing that floats.
> Kind → [overlay](../../constructs/visual/overlay.md).

## Reach for it when

- must use the FE SDK `Tooltip` for product and platform UI hints on hover and keyboard focus
- must give icon-only controls a visible hint through `Tooltip` and preserve their accessible names
- may expand a truncated label
- must carry text only; it takes no focus and holds nothing operable
- should stay optional — the app must work for a reader who never hovers

---

## Instead of

| Reach for | When |
|---|---|
| `HoverCard` | the hover previews a card of content rather than a label |
| `Popover` | the panel holds a control the reader must reach |
| [KeyboardShortcutText](keyboardShortcutText.md) | the label is only the accelerator for a command |

---

## Values

- should leave `openDelay` at `350` ms, `closeDelay` at `0` and `fadeDuration` at `200` ms
- should leave `placement` at `top`
- must stack a long but important tooltip, one fact per line: what it is, then its value (a date, an outcome),
  then the action hint in muted text; never one ` · ` sentence (developer, 2026-11-28: "for long but important
  tooltips use stacked info - this is convention for w2")
- must keep a short tooltip on one line

## Visibility

- must show at most one SDK tooltip per browser document, across Vue roots and portals
- must use the SDK's document ownership for hover, focus, and controlled opens
- must cancel the previous tooltip's pending timers and remove its body on handoff, including a fade in progress
- must preserve trigger focus during handoff and require a fresh interaction or open request to show the previous tooltip again
