# Spacing

*Last updated: 2026-11-27*

> The 3 spacing layers of an app page — around the cards, between them, inside each — their values and their owner.
> Which utilities spell them → [spacing utilities](../../../core/lla/constructs/tailwind/spacing.md).

## Values

| Layer | Base (phone) | `sm` 640px+ (tablet, 1024) | `xl` 1280px+ | Owner |
|---|---|---|---|---|
| page padding — around the cards | 12px | 24px | 32px | `AppFrame` default — `AppShellContent` `gutter="lg"` |
| gap between cards | 12px | 24px | 32px | the page's grid or flex — `gap-3 sm:gap-6 xl:gap-8` |
| card padding — header strip | 16px | 16px | 16px | SDK `Card` `padding="lg"` |
| card padding — content card | 24px | 24px | 24px | SDK `Card` `padding="xl"` |
| card padding — banner card | 16px; 12px under a 320px card | 24px from a 480px card; 16px top and bottom once one row (544px card) | 16px top and bottom, 24px sides | the card's own container query → [BannerCard](../../../core/mla/components/display/bannerCard.md#padding) |

- must set each layer only through its owner.
- may change a value as products need it; the value here and its owner change together
  (developer, 2026-11-26: "we may change as needed").

---

## Page padding

- must take the page padding from `AppFrame`'s page column — equal on all 4 sides, widening at `sm` and `xl`.
- must not override it in an app or a page — no padding through `contentClass`, no gutter of a page's own.
- must not add a second gutter inside the page column — a `px-*` / `p-*` wrapper or a `ContainerLayout`.

---

## Gap between cards

- must space a page's cards with the page padding's step — `gap-3 sm:gap-6 xl:gap-8` on their grid or flex.
- must let the parent own the gap → [spacing utilities](../../../core/lla/constructs/tailwind/spacing.md#the-utilities).

---

## Card padding

- must pad a card equally on all 4 sides, through the SDK `Card` `padding` prop.
- must give each card type one recipe at every width — a header strip (a one-row title and its actions) `lg`, every
  other content card `xl`.
- must not tune padding per instance — one card's `class="p-5"` or `px-4 py-3`.
- must add a card type that needs another step to [Values](#values) before it ships.
- must step a banner card by its own width, not the viewport's — its padding and layout bands live in
  [BannerCard](../../../core/mla/components/display/bannerCard.md) (developer, 2026-11-27, SCFD source card).

---

## Banned

- **a per-page gutter override** — `contentClass="p-4"`, a page's own `p-*` wrapper; reach for the `AppFrame` default,
  so every place keeps one frame edge.
- **an uneven gutter** — `px-4 py-6`; reach for one step on all 4 sides, so the edge reads the same on every side.
- **per-instance card padding** — `<Card class="px-5 py-3">`; reach for the card type's `padding` step, so two cards
  of one type never differ.

```vue
<!-- ✅ the frame pads the page, the grid gaps at the same step, each card type keeps its step -->
<div class="grid gap-3 sm:gap-6 xl:gap-8 lg:grid-cols-2">
  <Card padding="xl">…</Card>
  <Card padding="xl">…</Card>
</div>

<!-- ❌ a page gutter of its own, uneven, and a card tuned by hand -->
<div class="px-4 py-6">
  <Card class="px-5 py-3">…</Card>
</div>
```

---

## Why

- uneven vertical and horizontal gutters, and 6 ad-hoc card paddings in the SCFD console, came from each page
  choosing its own values; one owner per layer leaves a page nothing to choose.
