# Grid

*Last updated: 2026-11-29*

> The two-axis container — equal tracks and one gap, optionally per breakpoint.
> What a layout is → [layout](../../constructs/visual/layout.md).

## Reach for it when

- must align items across rows as well as down columns
- must change the track count at a breakpoint, through the responsive map
- should keep the tracks equal — an uneven split is an explicit `gridTemplateColumns`

---

## Instead of

| Reach for | When |
|---|---|
| [StackLayout](stackLayout.md) | the children run down one axis only |
| [TwoColumnLayout](twoColumnLayout.md) | one column is a fixed-width aside and the other flexes |
| [InlineLayout](inlineLayout.md) | the items wrap freely and need no column alignment |
| [ResizablePanelsLayout](resizablePanelsLayout.md) | the reader drags the split between the tracks |

---

## Values

- should set an explicit `gridTemplateColumns` style for non-uniform tracks

---

## Summary panels

An overview's opening row, such as SCFD's Attention and Categories (two columns from a 54rem container there).

- must place an overview's two summary panels side by side from the console's two-column breakpoint and stack them
  below it, the problems panel first (developer, 2026-11-29)
