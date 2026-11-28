# Widths: checked by tests

*Last updated: 2026-11-27*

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
- must run every size twice — under a mouse and under touch (Playwright `hasTouch` and `isMobile`, what DevTools
  device mode does); tablets and touch laptops report touch at desktop widths too (developer, 2026-11-27).

---

## On every layout change

A layout change is a new or redesigned component or page — in the fe SDK or in any product or platform app — a
spacing, size or breakpoint change, or a shell change.

- must run the whole set automatically before the change is reported done — the agent's done-check runs it, and the
  pull request or push gate runs it again; nobody picks which sizes to try.
- must cover, at every run: each breakpoint edge, portrait and landscape, mouse and touch, the assertions below.
- must look as well: Claude screenshots the changed page at the set's sizes, mouse and touch, and reads every
  capture before reporting the change done (developer, 2026-11-27: "I meant visual checks by you").
- must keep an app's suite to its key routes and generic assertions, never one test per component — a component's
  own browser test lives in the SDK (developer, 2026-11-27: "it won't be too saturated tests for each component").
- must check the same list in the mock while designing: each class's layout, both orientations, and the 44px reach of
  every control under touch.
- must design and check every new or changed component for touch, in the fe SDK and in every product or platform
  app: 44px reach through the invisible hit area, no box, position or visible-style change under touch that its spec
  does not declare, and a declared touch state for every hover reveal (developer, 2026-11-27: "consider when adding
  new component in both fe sdk and any service").
- must add a new SDK component to the SDK's coarse-pointer placement browser test
  (`CoarsePointerPlacement.browser.test.ts`); an app's own component is covered by the app's key-route suite.
- must run the set in parallel batches: each route split into size groups that run at once, the mouse and touch pages
  of one size loaded together, every assertion made on that one load (developer, 2026-11-27: "run those checks in
  batches like to check 2-3 things at once to avoid delays").
- must run only the changed route in one engine while building, and the whole set once per batch of changes, before
  the batch is reported done.
- must iterate a redesign at desktop width only, with no browser suite, while the developer is still shaping it; the
  other classes and the whole set run once the design settles (developer, 2026-11-27: "we'll work on pc first without
  playwright tests and once refined enough we'll then check and optimize for all").

---

## Assertions

Per key route and per width:

- must have no horizontal overflow: `scrollWidth <= clientWidth` for the document and for the main scroll region.
- must keep every interactive element's box inside the viewport horizontally, unless it sits in its own scroll
  container.
- must give touch targets at least 44 × 44px under a coarse pointer, at phone and tablet widths.
- must find no difference in any element's box or visible style between the mouse run and the touch run at one size,
  beyond the touch changes a component's spec declares ([own every touch difference](responsive.md#layout-rules)).

---

## Container queries

- must test a component with container queries at its pane widths: each threshold minus 1px, and at it.
- must list those thresholds in the component's spec.

---

## Engines

- must run Chromium and WebKit at every width.
- must run the touch pass in Chromium and WebKit at every size, desktop widths included.
- must run Firefox too for SDK components.

---

## Where

- must test SDK components in their browser tests.
- must test an app in its browser suite, on its key routes, for its declared classes ([delivery](../delivery/delivery.md)).
- must run on every pull request; a failure blocks.
- may keep visual baselines at the regime edges.
- manual counterpart → [widths checked by hand](widths-manual.md).
