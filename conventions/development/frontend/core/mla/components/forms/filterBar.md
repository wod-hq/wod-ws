# FilterBar

*Last updated: 2026-12-01*

> The row above a filtered collection: the search box, the main facet, the sort, and the results summary, with the rest of
> the filters folded into a panel.
> What a control is → [control](../../constructs/visual/control.md). The first two builds are Ocharo's
> `EventFilterCard` and SCFD's `SourceFilterBar` (`fe-harvest` `src/admin/harvestConsole/`). It moves into the fe SDK once
> it settles.

## Reach for it when

- must filter a collection the reader is looking at: a feed, a list of posts, a table of records
- must keep the count of matches in the bar, never in the tab or heading above it
  ([TabsGroup values](../display/tabsGroup.md#values))

---

## Instead of

| Reach for | When |
|---|---|
| [SearchInput](searchInput.md) alone | the collection is short enough that a search box is the only filter it needs |
| `ToggleGroup` | one facet switches the whole view, with no search and no count |

---

## Values

### Row

| Slot | Holds |
|---|---|
| start | the search box |
| facet | the main facet as pills; a dropdown with the pills inside once the strip is too narrow |
| sort | the date orders as one pill group |
| actions | the page's own buttons |
| end | `FilterSummary`: the filters button, `N of M`, refresh, then clear |

- must hold one row on desktop, and wrap only at narrower strips
- must end the row with `FilterSummary`, the filters button at its start and clear at its end (developer, 2026-11-27:
  "left side is advanced filters and right side is clear filters")
- must put refresh inside `FilterSummary`, after the count and before clear, so the count and the refresh of what it
  counts read as one control (developer, 2026-11-28: "add this inside the pagination control to make it one single
  control")
- must make a list's refresh an icon-only button (a `RefreshCw` ghost circle with an `aria-label` and a tooltip, its
  icon spinning while it reads) in the count pill's `actions` slot, never a separate text button beside the pill
  (developer, 2026-11-30, SCFD posts toolbar: "merge into pagination component and use only refresh icon for it")
- must keep a list's filters, count and refresh in a single strip on desktop (the pills first, the count pill at the
  end), wrapping only below desktop (developer, 2026-11-30, SCFD activity toolbar: "it must be single strip in desktop
  view")
- must draw a pill group (facet or sort) as one track with smaller option pills inset in it: 32px options in the 40px
  track, an even inset, unselected options without a border of their own (developer, 2026-11-28: "the dates should be
  smaller pills to look they are inside the pill")
- must put every facet beyond the main one into an inline panel that `FilterSummary`'s filters button opens on desktop;
  each applied panel filter also shows as a removable pill under the row
- must clear the search and every filter with clear, and keep the sort

### Facets

- must let a facet take several values; the values in one facet are any-of, and facets combine with and
- must keep zero-count options, muted and in a fixed order, so the pills never jump; a selected option always stays
- must count each option over the search and every selection except its own facet
- must put the dates as sort orders, never as filters: posted, harvested, deleted, each newest first, in one pill
  group (developer, 2026-11-27: "harvested, posted shouldn't be filter but order - just like in ocharo events a pill
  with 2 options also - another sort can be deleted date")
- must use a dropdown with pills inside for a facet with many values, such as language (developer, 2026-11-27)

### Scope

- must keep a platform service's bar to the general filters every source shares; a filter only some sources or one
  domain can answer (OLX params, rooms, price, event timing) belongs to the product's thin wrapper (developer,
  2026-11-27: "we should stick to more general filters inside scfd for simplicity")
- must sync the search, the filters and the sort into the address bar, owning only its own keys and leaving every
  other key alone; the default sort is not written
