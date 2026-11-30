# Lucide

*Last updated: 2026-11-30*

> The one icon set a product frontend uses, bound to the [icon contract](../icons.md).
> Purpose — the SDK already ships this set, so a second one doubles the glyph bundle and splits the visual language.
> Use case — adding an icon to a screen, sizing one, or replacing another set's glyph.

## Selection

- must use `lucide-vue-next` as the product's only icon set.
- must declare the version range the SDK declares, so the app and the SDK resolve one copy.
- must not add a second set — another icon package, an icon font, a sprite sheet.
- must not paste a set's SVG into a template; import the glyph component.
- must write a custom adapter component for a brand mark or a glyph the set lacks
  ([icons](../icons.md#providers)).

---

## Import

- must import each glyph by name from the package root — `import { RefreshCw } from 'lucide-vue-next'`.
- must not import the whole set, and must not resolve a glyph from a name string.
- must pass the glyph component to an SDK component's icon prop or slot.
- must render a glyph that carries meaning on its own through the SDK `Icon`, with an `aria-label`.
- must file the import in the third-party group ([imports](../../../../lla/notation/style/imports.md)).

---

## Values

| Size | Where |
|---|---|
| `12` | dense metadata — a table cell, a chip, a caption |
| `14` | inside a control — a button, an input, a menu trigger |
| `16` | beside body text — a nav item, a list row, a menu item |
| `20` | standalone — the `Icon` default |
| `24` and up | a state or hero mark — an empty state, a splash |

- should take a size from that scale; an off-scale size needs a reason in the layout.
- must set the size with the numeric `size` prop; a CSS-unit size goes on the class ([icons](../icons.md)).
- must draw every icon with the one stroke `--icon-stroke`, absolute at any size: never pass `stroke-width` to an icon,
  and render icons only through the SDK `Icon` (developer, 2026-11-30)
- must let a glyph inherit `currentColor`; a tone comes from a text token class, never a hex value.
- must take a severity glyph from the SDK's `SeverityIcons`, so each severity keeps one shape everywhere.
- must use `FolderDown` for a first pull (the harvested date on a post or event card, its sort option, a source's
  last-harvest action) and `FolderSync` for an update of the stored copy: one folder outline, so the two read as a
  pair (developer, 2026-11-28: "confirmed b")
- must use `FilePlus` for the publisher's post date and `FileX` for a post deleted or removed at its source, its date
  included: the post reads as a file, our storage as a folder, so the four dates read as two pairs (developer,
  2026-11-28: "confirmed file-plus and file-x")
- must use `Calendar` for the date or range of an event
- must pick a glyph whose own meaning is the value it labels: a date or a state takes a glyph of that thing, never
  an action glyph that only names a nearby verb, such as `Send` for a post date (developer, 2026-11-28: "tg icon
  isn't close… it means send which is action")

---

```vue
<!-- ✅ one set, named imports, the control's own slot -->
<Button><template #leading><RefreshCw :size="14" /></template>Refresh</Button>
<Icon :icon="TriangleAlert" aria-label="Deployment failed" />
<!-- ❌ a second set, and a glyph resolved by name -->
<IconRefresh />            <!-- @tabler/icons-vue -->
<Icon name="refresh" />
```

---

## Neighbours

- [icons](../icons.md) — the contract this provider satisfies
- [document](../../../../../shapes/app/platform/document.md) — the favicon and app icons, which are logo assets
- [logo system](../../../../../../../design/identity/logo-system.md) — the product symbol those assets export
