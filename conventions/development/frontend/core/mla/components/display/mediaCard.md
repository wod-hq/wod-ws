# MediaCard

*Last updated: 2026-12-01*

> The image-first card — the media fills it, and its text sits on a blurred fade at the foot.
> What a display is → [display](../../constructs/visual/display.md).

## Reach for it when

- must reach for it when a record leads with a picture — a post, an event, a listing — and its text fits a short
  panel: a pill row, a two-line title, one or two meta lines
- must lay several out in the auto-fill grid `repeat(auto-fill, minmax(min(100%, 17rem), 1fr))`, which gives 4, 3, 2
  and 1 columns from desktop to phone
- should give a record with no picture the `fallback` tile — its glyph, or its date for an event — never a stock image

---

## Instead of

| Reach for | When |
|---|---|
| [Card](card.md) | the record has no picture to lead with, or its content outgrows a short panel (tags, a summary, an extraction block) |
| [ImagePreview](imagePreview.md) | the picture itself is the content, not a cover for a record |

---

## Values

### Facts on the card

- must show on a card only the facts its source states exactly: a price read as data, the dates; a fact parsed or
  guessed from the text (rooms, area, floor) waits for the record's own page (developer, 2026-11-27: "in the card we
  only show what can be precise - like in processed cards, inside post page it's ok")
- must treat a value the publisher picks in a form as inexact when publishers often leave its default or pick it
  wrongly: a listing's stated address and its rent or sale choice stay off the card and show on the record's own page
  (developer, 2026-11-28: "sometimes people just click submit with default address")
- must label a listing card with its general category (`Real estate`) in the top pill, never the transaction; the
  category is the one choice publishers do not get wrong (developer, 2026-11-28)
- must show a price as the currency icon, then the exact amount
- must split a long place, where a card shows one (a processed record), into short pills (district, city), each
  truncating on its own with its full name in `title`
- must keep map links off a card whose place is not precise; they belong to a processed record, which has the exact
  place

### Content blur

The blur exists so the content can be read, so the content decides where it sits (developer, 2026-11-20: "the blur's
edge matches the content edge").

- must anchor the blur to the content block it carries, never to a fraction of the card or the media — a fixed
  `h-3/5` drifts off the content when a title wraps, the ratio changes or a pill row is added
- must reach full strength, the blur and the dark wash together, at the content's top edge — the top border of its
  first row, pills included — and hold it down to the card's foot
- must keep the whole fade above that edge: a `2rem` feather, transparent at its top, and nothing of the blur higher
- must size the layer from the content's own box: the blur is a child of the content container,
  `absolute inset-x-0 bottom-0 -top-8`, masked `linear-gradient(to top, black calc(100% - 2rem), transparent)`, so a
  taller content box carries the blur up with it
- must keep the wash and the blur at `bg-gradient-to-t from-black/80 via-black/45` with `backdrop-blur-xl`, white
  text over it, and its pills in the panel tint of § Overlay pill tints
- must leave the top-corner controls on the sharp image, each on its own glass — the blur never stretches up to
  reach them
- must apply the same rule to any content laid over imagery outside `MediaCard` — an image header with a title, a
  hero, a captioned tile

### Glass pill tint

- must tint pills over imagery by § Overlay pill tints, and verify the label and icon on a near-white image

### Overlay pill tints

- must pick a pill's tint by where it sits on the card, never by what it says
- must draw a pill straight on the photo — `topStart`, `topCenter`, `topEnd` or over the raw image — one step darker
  than the card's icon buttons on the photo (`bg-black/35`): `border-white/20 bg-black/45 text-white backdrop-blur-md`
  (developer, 2026-11-26: 35% read too light on the pills, 45% confirmed)
- must draw a pill resting on the blurred panel almost clear: `border-white/15 bg-white/10 text-white`, with no
  `backdrop-blur` of its own — the panel already blurs
- must keep the white text of both tints in both themes, never a theme token
- must keep each tint's hairline border on every pill and button over imagery; it was compared with borderless
  pills on real photos and kept (developer, 2026-11-28: "keep them - they actually make the pill look better")
- must override the 60% black of the SDK `InertPill` `glass` variant with these two; the SDK moves to them once the
  developer confirms the look
