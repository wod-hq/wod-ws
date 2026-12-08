# Constants

*Last updated: 2026-09-10*

> A single fixed value, or an unrelated group of them, declared once and read everywhere.
> Purpose — a literal repeated across files drifts, and nothing names what the value means.
> Use case — adding a fixed value, or choosing between a constant and an enum for a closed set.

## Const vs enum

- a single scalar, or unrelated values → a **`const`** (this file).
- a fixed **set** of related string values (a closed vocabulary) → an **enum** ([enums](enums.md)).

---

## Declaration

- must name a module-level constant **PascalCase** — `PresetIconSize`, `DefaultGradientEnd` — never `UPPER_SNAKE`
  ([naming](../notation/naming/naming.md)). Existing `UPPER_SNAKE` migrates gradually.
- must apply `as const` to literal object, array and tuple constants for compile-time readonly inference.
- must not claim `as const` freezes runtime values; use runtime freezing only where the API promises it.
- must co-locate constants with the module that owns them (`design/gradient.ts`); reserve a dedicated `Constants.ts`
  for a slice-wide set.
- prefer a named factory over an inlined literal for a repeated shape — `makeDefaultGradient(fg)`, not a hand-built
  object at each call site.

```typescript
/** Preset-icon glyph size (px). */
export const PresetIconSize = 16;

/** Linear-gradient direction presets — angle (deg) + arrow. */
export const Angles = [/* … */] as const;
```

---

## Literals

- must not write a value literal — string, number, regex — inside a function body, a `computed` or a template;
  declare it once at module level and read it by name.
- must declare a matching pattern as a named constant. A regular expression stored as a string ends in
  `Pattern`. A `RegExp` used for matching can end in `Regex` to distinguish it from that string.
- must reach for an enum member when the literal is one of a closed set ([enums](enums.md) § *Use*).
- may write inline: `''`, `0`, `1`, `-1`, booleans, Tailwind class lists, test and demo fixture data, SVG geometry
  attributes, and UI copy ([ui copy](../../../../../design/content/ui-copy.md)).
- may compare `import.meta.env.MODE` to a literal — the bundler folds only a literal, so the dead branch drops.
- must name an external value — a DOM, `Intl` or URL key, another package's value — as a constant or enum member.

```typescript
const ExhibitionTopicRegex = /exhibit|gallery|museum|art\b/; // ✅ named once
if (ExhibitionTopicRegex.test(topic)) return Glyph.Exhibition;

if (/exhibit|gallery/.test(topic)) return 'exhibition';      // ❌ inline pattern, magic string
```

---

## Comments

- must JSDoc every exported constant with a one-liner `/** … */` — include units / range when not obvious, `(px)`,
  `(0..1 extent)` ([documentation](../notation/documentation/documentation.md)).
- an internal (unexported) constant uses `/** @internal … */`.

---

## Neighbours

- [enums](enums.md) — the value-**set** sibling
- [extensions](extensions.md) — `{Noun}Extensions` helper objects
- [naming](../notation/naming/naming.md) — the casing rules these follow
