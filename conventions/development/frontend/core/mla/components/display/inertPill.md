# InertPill

*Last updated: 2026-12-01*

> The plain pill — a status or category word the reader cannot click.
> What a display is → [display](../../constructs/visual/display.md).

## Reach for it when

- must label a row or a card with a state, a category, or a plan name
- must stay inert; a pill the reader operates is a [Tag](tag.md)
- should sit in a [MetaInlineText](metaInlineText.md) row when several share a line

---

## Instead of

| Reach for | When |
|---|---|
| [Tag](tag.md) | the pill can be removed, so it carries a close button |
| [CountBadge](countBadge.md) | the pill's content is a number that caps at a maximum |
| [Status](status.md) | a coloured dot beside a word says it better than a filled pill |
| [MetricBadge](metricBadge.md) | the pill pairs a label with a value and a leading icon |
| `Alert` | the message is a severity-tinted callout at paragraph scale |

---

## Values

- should leave `variant` at `neutral` and `size` at `md`

---

## Labels and placement

- must write pill and badge labels in lowercase (`real estate`, `fashion`), and must put the icon in the pill's leading slot on the label's line, never inside the truncating label (developer, 2026-11-30, SCFD post cards)
- must sit a card's label pills at the card's top start, over the image (developer, 2026-11-30, SCFD post cards)
