# Shell

*Last updated: 2026-11-27*

> The frame every routed place renders inside — the bar, its trail, the navigation, the account menu, the page heading.
> Purpose — a product's places share one frame, so chrome is decided once and no page rebuilds it.
> Use case — standing up `AppLayout`, adding a destination, or placing an action that belongs to a whole page.

## Frame

- must build one frame, `AppLayout`, in `bootstrap/`, and mount it through a layout route
  ([routing](../routing/routing.md#places)).
- must render it through the SDK `AppFrame` (`@wow-two-beta/fe/presentation/layout`, fe `0.0.45`+), which fixes the
  bar height (56 px), the sidebar and rail widths (248 / 64 px), the collapse and where the account menu sits, so
  every console and app keeps one frame; the local `AppLayout` holds only its app list, nav, trail, bar controls,
  account and notices. Never hand-roll the grid or the scroll container, and never compose `AppShell` and `Navbar`
  directly in a product ([AppShell](../../../core/mla/components/layout/appShell.md) ·
  [Navbar](../../../core/mla/components/layout/navbar.md) are its parts). Contract and migration: the fe sdk's
  `AppFrame.spec.md` and `engineering/architecture/app-frame-migration.md`; first adopted by Ocharo's 7 apps,
  2026-11-10.
- must leave the page padding to `AppFrame` → [layout spacing](../layout/spacing.md#page-padding).
- must open the frame with a skip link to the single `<main>`
  ([landmarks](../../../core/lla/constructs/html/landmarks.md)).
- must return the main region to its top when the place changes.
- must render signed-out screens outside the frame — sign-in, an expired session, a first-load splash.

---

## Bar

- must place the product logo at the start of the bar, linking to the home place
  ([logo system](../../../../../design/identity/logo-system.md#composition)).
- must show the app version beside the logo
  ([versioning](../../../../repo/versioning/versioning.md#reporting)).
- must put primary navigation in the bar of a top-bar app, or in the rail of a sidebar app — one of them per app.
- must centre the logo over the rail's icon column while the sidebar is collapsed, and space the rail evenly: the
  first item 12 px under the bar with no blank heading row, each section divider midway between the items around it;
  the fe SDK `AppFrame` and `SidebarMenuSection` do both from fe `0.0.70`, so an app adds nothing (developer,
  2026-11-27: the logo sat 8 px off centre, Home 34 px under the bar).
- must keep every leading icon still when the sidebar collapses or expands: the rail's icon and the expanded row's
  leading icon are one element at one size and position, and expanding only reveals what follows it (developer,
  2026-11-27: "if icon is the first part of the longer icon that's shown in the expanded view - the longer icon should
  match the position exactly with that short icon").
- must build the expanded logo as the rail's symbol plus the lettering beside it, never as a second image whose
  symbol is drawn at another size ([logo system](../../../../../design/identity/logo-system.md#composition)).
- must mark the current destination `aria-current="page"`.
- must keep primary navigation one tap away at every declared screen class
  ([responsive](../responsive/responsive.md#navigation)).
- must end the bar with the account menu.
- must hide the bar on a phone while the reader scrolls down a page taller than the view (past 64 px) and bring it
  back on any scroll up; the fe SDK `AppFrame` does it by default (`canHideBarOnScroll`), so an app adds nothing.

---

## Trail

- must keep the phone bar's trail short — no root crumb, each crumb with the glyph it carries on desktop.
- must trim the parent crumb before the current place when the trail runs out of room.
- must keep a long crumb on one line ([typography](../../../core/lla/constructs/tailwind/typography.md#the-utilities)).

---

## Account menu

- must name who is signed in.
- must show each service's version ([versioning](../../../../repo/versioning/versioning.md#reporting)).
- must offer the colour mode — light, dark, system ([styling](../platform/styling.md#colour-mode)).
- must hold the account-level destinations that stay out of primary navigation.
- must end with sign out.

---

## Page heading

- must render one `<h1>` per place, carrying the label its navigation entry carries.
- may add one line of description under it ([UI copy](../../../../../design/content/ui-copy.md)).
- must place page-level actions beside the heading, at its trailing edge.
- must take the label from route metadata, so the heading, the navigation entry and the document title agree
  ([routing](../routing/routing.md#navigation)).

---

## Neighbours

- [app](../app.md) — the shape this vector belongs to
- [document](../platform/document.md) — what shows before the frame mounts
- [routing](../routing/routing.md) — the places the frame wraps
- [layout](../../../core/mla/constructs/visual/layout.md) — the kind `AppShell` and `Navbar` belong to
