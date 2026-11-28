# TabsGroup

*Last updated: 2026-11-27*

> One strip, one visible panel — sibling views of the same subject.
> What a display is → [display](../../constructs/visual/display.md).

## Reach for it when

- must show alternative views of one subject, exactly one at a time
- must compose the parts as siblings — `TabsList`, `TabsTab`, `TabsPanel`
- should keep the tab set small and stable; a growing set belongs in a nav

---

## Instead of

| Reach for | When |
|---|---|
| [AccordionGroup](accordionGroup.md) | the sections stack and more than one may be open |
| `ToggleGroup` | the strip sets a value rather than swapping a panel |
| `NavigationMenu` | the entries are routes rather than panels |
| [Carousel](carousel.md) | the panels are stepped through in order |

---

## Values

- should leave `orientation` at `horizontal`
- must keep every tab when the strip is wider than a phone — it scrolls sideways with a fade at the cut edge; never
  merge tabs to fit (developer, 2026-11-27: "I don't think we need to merge the tabs")
- must scroll the active tab into view when the page opens on it
- must stick the strip on a record's detail page → [BannerCard sticky](bannerCard.md#sticky)
- must not put a count in a tab — the count lives in the tab's content, in its filter results summary (developer,
  2026-11-27: "from the tabs - remove the numbers - we'll add it to the content itself - filters will have it")
