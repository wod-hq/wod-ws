# Dropdown

*Last updated: 2026-12-01*

> The rule for a dropdown of any type — its panel is the SDK's own floating surface, never the browser's native popup.
> Purpose — one look, one keyboard model and one theme on every browser and device; a native list ignores all three.
> Use case — building a screen with a choice, a menu, a filter or a sort.

## Gate

- must open every dropdown's panel through the SDK's overlay layer, whatever the dropdown's type
- must not render a visible `<select>`, `<datalist>` or any control whose open list belongs to the browser
- must not restyle a native list to look like the SDK's — its surface, focus, keyboard and dismissal come from the SDK
- applies to value, multi, combobox, listbox and menu dropdowns, pill selects, sorts, filters and any chooser built on them
- applies in every product, domain kit and admin screen, with no exception for internal tools (developer, 2026-11-22)

---

## Which component

| The dropdown | Reach for |
|---|---|
| sets one value from a set | [SelectPicker](../forms/selectPicker.md) |
| sets several values | [MultiSelectPicker](../forms/multiSelectPicker.md), or `PillSelect` when the choices show as pills |
| sets one value by typing to narrow | [ComboboxPicker](../forms/comboboxPicker.md) |
| runs a command | [DropdownMenu](../nav/dropdownMenu.md) |
| holds any other panel | [Popover](popover.md) |

- must compose an application sort, filter or toolbar dropdown from these, never from a native element
- may wrap one for translated labels and product layout; must not duplicate its panel mechanics

---

## Native elements

- may keep a native `<select>` only hidden behind an SDK picker that owns the panel, for form submission
- must replace a visible native `<select>` with `SelectPicker`, keeping the semantic values -> [adoption](../forms/selectPicker.md#product-adoption)
- must treat a native-looking panel in a screenshot or review as a defect in the dropdown that opened it
