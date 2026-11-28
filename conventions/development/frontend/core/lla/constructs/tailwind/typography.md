# Typography

*Last updated: 2026-11-27*

> Every type utility — size, weight, family, alignment, wrapping — and the spellings a translation breaks.
> Purpose — the type scale is a fixed set of steps, and a size outside it is a design decision made in passing.
> Use case — reach here before sizing, weighting or truncating text.

## The utilities

| Utility | Applies | Verdict |
|---|---|---|
| `text-xs` · `text-sm` · `text-base` · `text-lg` · `text-2xl` · `text-3xl` · `text-5xl` | the [type ramp](#type-ramp)'s steps, each with its own line height | `use` |
| `text-xl` · `text-4xl` · `text-6xl` and above | scale steps outside the ramp | `banned` |
| `font-normal` · `font-medium` · `font-semibold` · `font-bold` | the weight scale | `use` |
| `font-sans` · `font-mono` | the family tokens | `use` |
| `leading-none` · `leading-tight` · `leading-relaxed` | line height overriding the size step's default | `use` |
| `tracking-tight` · `tracking-normal` · `tracking-wide` | letter spacing | `use` |
| `text-left` · `text-center` · `text-right` | alignment | `use` |
| `text-start` · `text-end` | alignment that follows the writing direction | `use` |
| `italic` · `not-italic` | slant | `use` |
| `uppercase` · `lowercase` · `capitalize` · `normal-case` | letter casing, applied visually | `use with care` |
| `underline` · `line-through` · `no-underline` · `underline-offset-*` | decoration | `use` |
| `truncate` | one line, clipped with an ellipsis | `use` |
| `text-ellipsis` · `text-clip` with `line-clamp-*` | a clamp across several lines | `use` |
| `whitespace-nowrap` · `whitespace-pre` · `whitespace-pre-wrap` | how whitespace and breaks are kept | `use` |
| `break-words` · `break-all` · `text-wrap` · `text-balance` | where a long run may break | `use with care` |
| `tabular-nums` · `ordinal` · `slashed-zero` | font features, for numbers that must not jitter | `use` |
| `list-none` · `list-disc` · `list-decimal` · `list-inside` | list markers ([lists](../html/lists.md)) | `use` |
| `indent-*` · `align-middle` · `align-baseline` | first-line indent, and inline alignment | `use with care` |
| `text-[10px]` | the ramp's micro step, inside an SDK dense control only | `use with care` |
| any other arbitrary size — `text-[11px]`, `text-[13px]`, `text-[15px]` | a size between ramp steps | `banned` |
| `antialiased` · `subpixel-antialiased` | font smoothing | `use with care` |
| `uppercase` as the only way a label reads as a label | casing carrying meaning | `banned` |
| `truncate` on a flex child with no `min-w-0` | an ellipsis that never appears | `banned` |
| a raw font stack — `font-['Geist']` | a family outside the token | `banned` |
| `whitespace-nowrap` on user-supplied text | a string that cannot wrap and so overflows | `banned` |

- must take every size from the [type ramp](#type-ramp), by the text's role.
- must reach for `tabular-nums` on any number that updates in place — a timer, a counter, a price.
- must pair `truncate` with `min-w-0` on a flex child ([sizing](sizing.md)).
- must truncate a long name in a one-line strip — a bar, a trail, a header strip, a list row — never wrap it.
- must set the full name as the truncated element's `title`; the touch route → [overflow](overflow.md#the-utilities).
- must declare a family as a `--font-*` token, then consume it as `font-sans` / `font-mono`
  ([custom properties](../css/custom-properties.md)).
- must style authored article prose through the `.prose` scope, not per-run utilities ([css](../css/css.md)).
- must keep `uppercase` decorative — the readable label stays in the markup.

---

## Type ramp

Every text size in the SDK and in every app comes from these eight steps; there are no others, from the smallest badge
to a landing hero (developer, 2026-11-27: "we'll stick to them in future as well (very big or very small text etc)").

| Step | Size | Utility | Role |
|---|---|---|---|
| micro | 10px | `text-[10px]` | glyph-sized text inside an SDK dense control: a badge count, a `kbd` key, a map pin label |
| meta | 12px | `text-xs` | status, counts, timestamps, captions, table headers, pills and badges, chart labels, helper and error text |
| body | 14px | `text-sm` | the default: tabs, links, buttons, field text under a mouse, table cells, list rows, card and post titles, a stat inside a card |
| reading | 16px | `text-base` | running text of three lines or more — a description, captured text, an article — and field text under touch |
| title | 18px | `text-lg` | an entity's name, a card or section heading, a dialog or sheet title |
| page | 24px | `text-2xl` | a page's own `h1` |
| display | 30px | `text-3xl` | a KPI tile's number, an empty or error screen's headline |
| hero | 48px | `text-5xl` | a marketing or landing hero, never inside the app shell |

- must pick the step by the text's role, never by how it looks next to its neighbours — one role, one step, on every
  page.
- must carry emphasis inside a step by weight or colour, never by a size between two steps.
- must keep one component to three steps at most, and one screen to five.
- must keep the same steps at every width; only display and hero step down once on a phone (30 → 24, 48 → 30).
- must keep each step's default line height; `leading-tight` or `leading-none` only for a one-line strip or a number.
- must leave avatar initials and icon glyphs to their component — they size with the graphic, not the ramp.
- must map an off-ramp size by role when migrating: 11 → 12; 13 → 12 (meta) or 14 (body); 15 → 14 (body) or 18
  (heading); 20 → 18 or 24; 36 → 30.
- must add a step only through this table, never in a component (developer, 2026-11-27: "should we stick to a set
  of font sizes everywhere?").

---

## Banned

- **`uppercase` carrying the meaning** — reach for the words themselves; the utility changes only the rendering, so a
  screen reader announces the original casing and the label the user hears is not the one on screen.
- **`truncate` on a flex child with no `min-w-0`** — reach for `min-w-0`; the item's default minimum is its content
  width, so the ellipsis never appears and the row overflows instead.
- **a raw font stack** — reach for the `--font-*` token; a stack written in a class is invisible to an app overriding
  the family, so one component keeps the SDK's font after a rebrand.
- **`whitespace-nowrap` on user-supplied text** — reach for `truncate`; a long unbroken string forces its container
  wider than the viewport, adding a horizontal scrollbar to the whole page.

```vue
<!-- ✅ scale step, tabular figures for a value that updates, truncation wired to shrink -->
<span class="min-w-0 truncate text-sm font-medium">{{ file.name }}</span>
<span class="text-xs tabular-nums text-muted-foreground">{{ elapsed }}</span>

<!-- ❌ nowrap on user text — one long name widens the page -->
<span class="whitespace-nowrap text-sm">{{ file.name }}</span>
```

---

## Neighbours

- [color](color.md) — the foreground tokens these sizes are painted in
- [flexbox](flexbox.md) · [overflow](overflow.md) — what makes `truncate` work
- [text](../html/text.md) — the elements carrying the meaning behind the weight
- [custom properties](../css/custom-properties.md) — where `--font-*` is declared
