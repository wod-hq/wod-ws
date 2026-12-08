# Styles

*Last updated: 2026-12-02*

> A named visual style — fill, wash, edge and text as one `@utility` (`surface-frost`) — the SDK ships and any component
> or product picks by name; the palette steps and blur it is built from.

## Palette

- must draw colour over media from the two step families: `frost-N` (white) and `shade-N` (black).
- must keep the steps at every 5 from 0 to 100 — `frost-0` is transparent, `shade-100` is the opaque base.
- must let one knob per family set its base colour — `--frost-color` (`#fff`), `--shade-color` (`#000`).
- must not write `black` / `white` with an alpha (`bg-black/45`, `border-white/20`); the step is `bg-shade-45`.

---

## Ownership

- must define each style once, in the SDK stylesheet, as a standalone `@utility` that reads right on its own.
- must not define a style inside a component's variant; a variant names the style it picks (`frost: 'surface-frost'`).
- must name a style in 2–3 words, with no qualifier the name does not need (`surface-frost`, not `surface-media-frost`).
- must fix a wrong or missing style, size or tint in the SDK, never work around it in a product.
- must name a component variant after the style it picks — variant `frost` is `surface-frost`, in every component;
  a style word never names another look.
- must read a style's class from the SDK `SurfaceStyle` enum (`SurfaceStyle.Frost`), never a class string.
- must keep the style catalog — each style, its members (knobs) and their defaults — in the SDK's
  `engineering/architecture/theming.md` § *Palette steps and styles*; this doc keeps the rules.

| Style | Variant word | Look |
|---|---|---|
| `surface-frost` | `frost` | light pane |
| `surface-tint` | `tint` | dark tinted pane |
| `surface-glass` | `glass` | translucent themed pane and edge, no blur |
| `surface-blur-{size}` | — | blur behind, its own axis |

---

## Knobs

- must expose every tint a style draws — fill, wash, shade, edge, text — as a knob with an SDK default.
- must read a knob at the use site with its fallback — `var(--frost-fill, <frost-20>)` — so `:root` or any subtree can
  set it.
- must default a knob to a palette step, never a hard-coded colour.
- must not hard-code a step inside a component variant; the variant picks a style, the style reads its knobs.

---

## Blur

- must apply blur as its own axis, `surface-blur-{size}`, never inside a fill style.
- must not use `blur-*` for it — `blur-*` blurs the element itself; `surface-blur-*` blurs what is behind.
- must keep `surface-glass` blur-free; a frosted pane is `surface-glass surface-blur-md`.

---

## Products

- must tune a style through its knobs in the app stylesheet — `:root { --tint-shade: var(--color-shade-60); }`.
- must not restyle an SDK component with classes — no size, height, padding, gap, tint or border classes on it.
- must not wrap an SDK component in a product copy that restyles it.

---

## Components

- must render the style the caller passes, and never switch it on its own — an image loading or failing changes nothing.
- must leave the layout around a style to the product — whether a card draws a dark panel is the card's decision.
