# Relation model: what the Kettle Cut build taught

*2026-12-02, from authoring Kettle Cut by hand (`gen/kettle-cut.mjs`, `model/relations.json`). Feeds the level-design convention doc.*

## Fields a prop declaration needs

- `footprint` [hx, hz] in metres, from the collider or else the bounds. The seat stamp, the overlap test and a pad's size all need it first. The generator had to carry its own `FOOT` table.
- `contact`, one of:
  - `pad`: a flat pad under the whole footprint;
  - `plinth`: painted concrete footing plus a stamp;
  - `embed`: sunk by a share of height;
  - `stilts`: legs reach the ground, so the body can float level;
  - `natural`: seat origin plus a species sink.
- `embed` in metres, or a share of height (rocks about 0.2 of height, logs 0.07). This is a negative lift, `transform.position[1]`, which the engine already honours.
- `pad`: kind (asphalt / concrete / gravel / packed), margin (0.6 m worked), blend (1.5 m; ≤ 27° for bots), level rule (centre height, or the named pad's level).
- `companions`: `{ preset, count, offset band (m), facing rule, side }`. Examples: fuel 3–5 m from a generator, away from the door; a truck on the road beside a bay; floodlights at pad corners facing the primary; feed cabinets 3–4 m off a mast.
- `on`: the pad or route the prop belongs to.
- `group`: the companion set. The engine's `group` already moves a set as one in the designer, so it is the closest existing home for "companions".
- `role`: primary (the AI places it) or companion (the solver derives it).
- `symmetry`: whether the collider is centred. `building-relay` (x −6.0…7.2) had to shift 0.6 m to mirror, so a mirror solver needs the collider centre, not the origin.
- Routes: points, tread width, verge channel, and a vegetation rule (which scatter layer reads the verge).

## What the engine cannot express today

- Layout (`Zone`): no pads, no routes, no relations. Pads exist only on `WorldSite.pads` and `terrain.recipe.pads`. `LevelSite` has no `pads` field; a Level can inject them only through `add: {"terrain.recipe.pads": …}`.
  - Their default 6 m falloff re-shapes ground the layout already sculpted, and the designer's seat preview never sees them.
  - Kettle Cut therefore bakes every pad and seat into the f32 and paints its surface. The pad as data is lost after the bake.
- Seating takes the highest of 9 footprint samples and adds the lift. On non-flat ground a prop floats on its high corner unless the ground under it is flattened first. The engine has no "flatten under footprint" on placement.
- Vegetation along a route: no "along a line" scatter rule. The workaround is engine-native and works: paint a verge channel (`grass`), and give a scatter layer a `mask` rule on it.
  - Copses use `mud` the same way, and cost no site triangles because scatter belongs to the World, not the site.
  - The price: two paint channels are spent as data, and they render as surfaces.
- Budgets: the arena class allows 20 distinct builds and 150,000 level-0 triangles per site. Placed trees (4.2k triangles each) and bushes (1.2k each) do not fit beside the structures, so vegetation must stay scatter. A solver must know each preset's triangles and the class budget.
- Companions are invisible to the runtime: `group` is editor-only, and no check fails when a generator loses its fuel.

## Engine and designer changes before a solver is possible

1. Zone `pads[]` (rect or disc, kind, level rule, blend) that the designer and the publish apply in the same order. Each placement takes `pad: <id>`, so seating reads the pad level and never the 9-sample max.
2. A seat-stamp primitive: flatten under a footprint plus margin, and the designer's Flatten driven by a placement. The 9-sample rule stays as the fallback only.
3. A catalog `contact` block per recipe: footprint, contact kind, default embed share, stilt legs, collider centre, triangles at level 0.
4. Zone `routes[]` (points, width, verge channel) that publish turns into grades, clearings and verge paint. This is what Level `trails` does today, but in the layout, so the designer shows it.
5. Companion rules in the catalog, plus a `levelChecks` rule for arenas that flags any primary missing its required companions, and any made prop whose footprint spread exceeds 0.05 m. `gen/measure.py` already runs both checks.
6. The SceneBudgets audit exposed per site to the designer before publish (distinct builds, triangles, lights), so a solver can stop at the budget.
7. A mirror helper: place West, derive East by x → −x with the collider-centre correction, checked by a mirror-asymmetry metric (Kettle Cut: 0.02 % of cells).
