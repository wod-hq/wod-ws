# Device class

*Last updated: 2026-11-25*

> How a frontend service detects the device class and serves the class its product declares.
> Purpose — every service reads the device the same way, so a layout follows the class, not a guess.
> Use case — wiring an app's root, choosing a layout by class, or sizing touch targets.

## Reading

- phone when the viewport is narrower than `md` (768px), or the primary pointer is coarse and the viewport is under 500px high.
- tablet when the viewport is narrower than `lg` (1024px); otherwise desktop.
- reactive: rotating a phone or docking a keyboard re-classifies without a reload.
- the served class is the largest declared class not wider than the device, else the smallest declared — the rule of
  [supported widths](responsive.md#supported-widths).

---

## Wiring

- must call `provideDeviceTargets(targets, scale)` once, in the root component's setup of every frontend service —
  products, consoles, SCFD and Ocharo UIs.
- `targets` must be the classes the service's design spec `## Screens` declares ([device targets](responsive.md#device-targets)).
- `scale` must be the breakpoint scale the service's CSS uses — the SDK `TailwindBreakpoints` for a Tailwind app.

---

## Reading the class

- must read the class in script only through `useDeviceClass()`.
- must lay out by `effective`.
- must size hit targets by `isCoarsePointer`.
- never decide a class from the user agent, `window.innerWidth` or an ad hoc media query.

---

## In CSS

- must key CSS off the served class through the SDK variants `phone:`, `tablet:` and `desktop:` (and their `not-*`),
  never a hand-written `data-device-class` selector.
- must write them only as overrides of an unattributed base layout: the attribute is absent on the server, before mount
  and in an app that never calls `provideDeviceTargets`, so every variant is off and every `not-*` is on.
- must keep `sm:`..`2xl:` for width-only decisions; a decision about the layout the shell serves uses the class
  variants — `max-md:hidden` or `md:hidden` follows width while the shell may be forced to the phone layout.

---

## Shell

- `AppFrame` follows the provided class by itself: the phone layout when the effective class is phone, e.g. a landscape
  phone or a product that declares no tablet.
- `AppFrame`'s `isPhone` prop overrides it.
- a custom shell reads `useDeviceClass().effective`.

---

## Verification

- must test both orientations of the phone and tablet sizes in the automated sweep, judged by device class —
  [widths by tests](widths-automated.md).
