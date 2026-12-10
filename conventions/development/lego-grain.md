# Lego grain

*Last updated: 2026-12-09*

> Split anything a second consumer could take on its own into its own piece; never split below one choice a consumer would make.

---

## Use

- default lens for designing anything under wow2 -- a type, a model, a module, a package, a UI piece, a doc
- key: `-lego` -- type it in any wow-two chat to check a design against this doc
- model: Tailwind -- one purpose per utility, values from a curated scale, tokens any code can read
  ([theme](https://tailwindcss.com/docs/theme))

---

## Split

- must give a value, model or piece of logic its own unit once a second consumer could need it alone
- must keep values out of the code that uses them -- limits in `Constants`, source values in `Settings`, tokens in the theme
- must keep each outside source's values in their own model, as the source gave them -- config in `Settings`, a wire body in a `Dto`
- must build what the code decides into a separate model -- `Options`, a `Model` -- from the source model, never in place
- must let a consumer read the source model when it needs the original value, never derive it back from the built one

---

## Floor

- must not split below one meaningful choice -- a unit no consumer would take alone stays inside its owner
- must offer a curated set -- defaults, a scale, named presets -- never an open field where a choice will do
- may keep a typed escape hatch at the boundary for the rare value outside the set, local to its consumer
- must compose an orthogonal concern as its own axis -- it applies to any unit, never multiplies the units

---

## Test

1. could a second consumer want this without its owner? yes -> split it out
2. does it mix a value that came in with one the code decided? yes -> split source from built
3. would a consumer ever take this piece alone? no -> fold it back
4. does the consumer pick from a set, or from anything? anything -> give it a scale or defaults

---

## Examples

- validation limit
  - too coarse: `50` inside the validator
  - lego grain: `NameConstants.MaxLength`, read by the validator, EF config and the UI hint
  - too fine: a `Constants` class per field
- module config
  - too coarse: one `FetchOptions` that config and code both write; the original value is lost
  - lego grain: `FetchSettings` as the section gave it -> `FetchOptions` built from it plus code
  - too fine: a `Settings` type per key
- packages
  - too coarse: one package with HTTP, pages, browser and sessions
  - lego grain: `Ore.Http` standalone, `Ore.Pages` over it, `Ore.Browser` an opt-in route
  - too fine: a package per class
- styling
  - too coarse: a `.card` class per screen
  - lego grain: `p-4` = padding x spacing step 4; `md:` a separate axis
  - too fine: a magic number per element: `style="padding:13px"`

---

## Neighbours

- [sdk-extraction](sdk-extraction.md) -- where a piece lives once it is split out
- [swappable-modules](swappable-modules.md) -- one contract, interchangeable adapters
- [contract-first](contract-first.md) -- every piece a consumer receives or passes goes through a contract
- [vector completeness](dev-cycle.md#vector-completeness--build-the-whole-vector-not-the-ask) -- which capabilities a vector ships
