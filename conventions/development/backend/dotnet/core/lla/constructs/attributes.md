# Attributes

*Last updated: 2026-12-10*

> How an attribute class is declared and how an attribute is written on a symbol.
> Purpose — an attribute line carries only the arguments that change behaviour, so a written argument always reads as a choice.
> Use case — reach here before declaring an attribute class or writing a named argument on any attribute.

## Defaults [REQUIRED]

- must not pass an argument whose value equals the attribute's default — positional or named (developer, 2026-12-10).
- must check the attribute's documented default before writing a named argument; the table lists the ones met so far.
- must drop `Inherited` from an `[AttributeUsage]` whose targets include none of `Class`, `Method`, `Property`, `Event`, `Parameter`, `ReturnValue` — elsewhere no member inherits it, so any value is a no-op.

| Attribute | Default, never written |
|---|---|
| `[AttributeUsage]` | `AllowMultiple = false` · `Inherited = true` |
| `[JsonIgnore]` | `Condition = JsonIgnoreCondition.Always` |
| `[Required]` | `AllowEmptyStrings = false` |
| `[StringLength]` | `MinimumLength = 0` |
| `[Obsolete]` | `error: false` |
| `[EditorBrowsable]` | `EditorBrowsableState.Always` |
| `[GeneratedRegex]` | `RegexOptions.None` |
| `[LoggerMessage]` | `SkipEnabledCheck = false` |
| `[ResponseCache]` | `NoStore = false` · `Location = ResponseCacheLocation.Any` |
| `[DataMember]` | `IsRequired = false` · `EmitDefaultValue = true` |
| `[Index]` (EF Core) | `IsUnique = false` |
| `[CollectionDefinition]` (xUnit) | `DisableParallelization = false` |

```csharp
// wrong: both named arguments restate the defaults for a field target
[AttributeUsage(AttributeTargets.Field, AllowMultiple = false, Inherited = false)]

// right
[AttributeUsage(AttributeTargets.Field)]
```

---

## Declaring an attribute

- must declare the class `sealed` — reflection lookups stay exact and fast (CA1813).
- must name it `{Name}Attribute` and write it without the suffix at the use site: `[CategoryRoute("/x/")]`.
- must declare `[AttributeUsage]` with the targets it fits; without it the attribute fits every target (CA1018).
- must take required data as constructor parameters and optional data as settable properties, written as named arguments.
- must expose each constructor parameter as a get-only property of the same name (CA1019).

---

## Neighbours

- [constructs](constructs.md) — `sealed class`, the form an attribute class takes
- [reference data](../../mla/constructs/data/reference-data.md) — enums whose members carry their data as attributes
