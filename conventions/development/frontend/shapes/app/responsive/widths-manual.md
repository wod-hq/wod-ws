# Widths: checked by hand

*Last updated: 2026-11-25*

> The widths a developer looks at by hand before UI work closes, and what to look for at each.
> Purpose — the same few DevTools preset widths every time, so a layout is never judged at one width per class.
> Use case — closing a page, shell change or version; reporting which widths were checked.

## Floor

- must check from 320px: the SDK works from 320 always (WCAG 2.2 SC 1.4.10 Reflow).
- must take a product's floor from its narrowest declared class ([device targets](responsive.md#device-targets)).
- must check only the declared classes: phone 320–767, tablet 768–1023, desktop 1024+.
- must not verify an undeclared class ([supported widths](responsive.md#supported-widths) says how it is served).

---

## Breakpoints are media queries

- Tailwind `sm md lg xl 2xl` compile to `@media (min-width: 40rem | 48rem | 64rem | 80rem | 96rem)` — 640, 768,
  1024, 1280, 1536px at the default 16px base; `max-*` variants compile to `not all and (min-width: …)`.
- SDK `useBreakpoint` reads the same widths through `matchMedia` when the app passes the same scale.
- must pick automated widths from the build's own thresholds; the manual set is the DevTools presets.
- a container query (`@container`) answers to its component's width, not the viewport's: a split pane crosses it
  with the viewport unchanged.

---

## The set

- must check exactly the Chrome DevTools device-toolbar presets, portrait only:
  - 320 (Mobile S)
  - 375 (Mobile M)
  - 425 (Mobile L)
  - 768 (Tablet)
  - 1024 (Laptop)
  - 1440 (Laptop L)
- the edges 640 and 1280 stay covered by the [automated sweep](widths-automated.md#the-set) (w-1 and w at every
  breakpoint), so dropping them from the manual set loses no breakpoint coverage.

### Added later

Not required today; each step is added when its risk shows up.

- 640 and 1280 by hand: the `sm` and `xl` edges, to see what the sweep's assertions cannot — density and wrapping.
- ~690 (a half-screen pane): container queries crossed with the viewport unchanged, in split windows.
- 2560: content stopping at its max width on a very wide screen.
- 844 × 390 (landscape phone): a short-height shell — pinned bars eating the viewport, dialogs taller than it.
- landscape rotation of phone and tablet presets: layouts that hold in portrait and break turned.
- a real phone: touch, safe areas and browser chrome that DevTools emulation does not reproduce.

---

## What to look at

- must look for wrapping that breaks a line or a control.
- must look for density: crowded or sparse at that width.
- must look for labels clipped or hidden.
- must look for tab strips that clip without a cue that more tabs exist.
- must look for touch targets under 44 × 44px on phone and tablet.
- must confirm nothing is reachable only by hover.

---

## How

- must use DevTools Responsive mode, with the width typed into the dimensions box.
- may show the page's media queries: device toolbar menu → Show media queries; a click on a segment resizes the
  viewport to that threshold.
- the bar lists media queries only; container queries do not appear there.
- must resize the pane to cross a container query: the SCFD console's sit at 25, 34, 43, 54 and 67rem of component
  width (400, 544, 688, 864, 1072px).
- must reload after a width change when a load-time gate matters.

---

## Report

- must name the widths checked and the widths skipped, with a capture per width.
- automated counterpart → [widths checked by tests](widths-automated.md).
