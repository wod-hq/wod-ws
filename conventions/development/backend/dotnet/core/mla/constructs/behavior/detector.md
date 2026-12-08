# Detectors

*Last updated: 2026-12-03*

> A pure type that checks whether one known condition is present in an input and names it.
> Purpose — one recogniser per condition, so a new condition is a new type and a caller never branches on input shape.
> Use case — naming a condition in an input; a gate in a fetched response, a content type, a language, a device class.

## Location

### Folder
- must sit in a `Detectors/` folder beside the concern whose input it inspects.

### File
- file rules → [one type, one file](../../mla.md).

---

## Declaration

### Type doc

#### [Summary](../../../lla/notation/documentation/summary.md)
- must start a concrete implementation with **Detects**, naming the one condition it looks for.
- interface starter → [language constructs](../../../lla/constructs/constructs.md) § *Behavior components*.
- must not describe how the condition is recognised — the markers change without the contract changing.

```csharp
// ✅ names the condition
/// <summary>Detects a Cloudflare challenge page in a fetched response.</summary>
// ❌ lists markers, so the doc goes stale on the first added marker
/// <summary>Detects a response with status 403 and a cf-mitigated header.</summary>
```

### Construct
- declaration and injection → [behavior](behavior.md) § *Shared rules*.
- must expose the check through an `I{Concern}Detector` interface.
- must declare a synchronous `Detect({Input})` returning `{Kind}?`, or a verdict record — the type is pure, so it
  has no async form.
- must be registered through an explicit `Add{Concern}Detector<T>()` opt-in; nothing self-registers.

### Type name
- must suffix with `Detector`, named for the **condition** — `CloudflareChallengeDetector`.
- must reach for `Validator` instead when the question is whether the input is correct — a detected condition is
  valid input of another kind.
- must reach for `Parser` instead when the answer is an extracted structure — a detector only names a condition.
- must reach for `Service` instead when one orchestrator decides — a detector is one link in a chain of recognisers.
- must reach for `Broker` instead when the check calls out of process.
- must not suffix with `Classifier` (one model sorting every input into a class, with an ML meaning), `Matcher`
  (taken by routing and file globbing) or `Identifier` (reads as an ID value in .NET).

```csharp
// ✅ one condition, one detector
public sealed class CloudflareChallengeDetector : IChallengeDetector
// ❌ `Identifier` reads as an ID value, so the role stays unsaid
public sealed class ChallengeIdentifier : IChallengeIdentifier
```

---

## Content

- must be pure compute — no I/O, no state, and no mutation of the input.
- must answer for its own condition only; an empty answer means "not mine".
- may be one of many detectors registered for one concern, run as a chain in registration order — the first
  non-empty answer wins.
- must not depend on the order of its siblings beyond that rule, and must not read another detector's answer.
- must not repair, act on or persist what it detected — acting on the answer belongs to the caller.
- examples → `IChallengeDetector` (fetch — a Cloudflare gate, a CAPTCHA or a block page in a fetched response).
- data-shape checks → [validators](validator.md); format decoding → [parsers](parser.md).
