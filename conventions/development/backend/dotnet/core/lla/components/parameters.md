# Parameters

*Last updated: 2026-12-15*

> The inputs a method declares, and the defaults a caller may leave out.
> Purpose — a caller reads every default from the signature, never from an implementation.
> Use case — reach here when a method takes an optional parameter.

## Defaults

- must show an optional parameter's default in the signature — a constant, or `default` of a struct whose type names
  that value, as `CancellationToken.None` and a per-call options `Default` do (developer, 2026-12-15).
- must not default a parameter to `null` that the body replaces — the default then lives in each implementation, out
  of sight of the interface.
- may default to `null` when null is the meaning itself — `string? filter = null` reads "no filter".
- may enforce both with an analyzer that flags a `= null` parameter the body replaces through `??` — optional.
- per-call options → [options](../../mla/constructs/data/options.md#per-call-options).
