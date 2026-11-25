# Widths: checked by tests

*Last updated: 2026-11-25*

> The widths browser tests check on every pull request, and the assertions made at each.
> Purpose — a layout that breaks at a breakpoint edge fails the build, not a reviewer's eye.
> Use case — writing an SDK component's browser test, or an app's browser suite for its key routes.

## The set

| Device size | Portrait | Landscape (turned) |
|---|---|---|
| phone S | 320 × 568 | 568 × 320 |
| phone M | 375 × 667 | 667 × 375 |
| phone L | 425 × 926 | 926 × 425 |
| tablet | 768 × 1024 | 1024 × 768 |

- must run every phone and tablet size in the table in portrait and landscape.
- must test, for each breakpoint of the app's scale, the width just below it and the width at it: 639/640, 767/768,
  1023/1024, 1279/1280, 1535/1536.
- must test 1440 and 2560.
- must also test the short-height landscape phone 844 × 390 (667 × 375 is already in the table).
- must run every check under [Assertions](#assertions) at every size in the table.
- must judge a landscape phone by its device class, not by width alone: height under 500px with a coarse pointer
  is a phone ([screen classes](responsive.md#screen-classes)).
- must follow the app's own scale when it customises breakpoints.

---

## Assertions

Per key route and per width:

- must have no horizontal overflow: `scrollWidth <= clientWidth` for the document and for the main scroll region.
- must keep every interactive element's box inside the viewport horizontally, unless it sits in its own scroll
  container.
- must give touch targets at least 44 × 44px under a coarse pointer, at phone and tablet widths.

---

## Container queries

- must test a component with container queries at its pane widths: each threshold minus 1px, and at it.
- must list those thresholds in the component's spec.

---

## Engines

- must run Chromium and WebKit at every width.
- must emulate touch on phone widths.
- must run Firefox too for SDK components.

---

## Where

- must test SDK components in their browser tests.
- must test an app in its browser suite, on its key routes, for its declared classes ([delivery](../delivery/delivery.md)).
- must run on every pull request; a failure blocks.
- may keep visual baselines at the regime edges.
- manual counterpart → [widths checked by hand](widths-manual.md).
