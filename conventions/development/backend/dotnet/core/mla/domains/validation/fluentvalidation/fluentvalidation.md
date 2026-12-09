# FluentValidation

*Last updated: 2026-12-09*

> FluentValidation rule authoring behind the SDK [validation contract](../validation.md).

## Authoring

- must inherit `AbstractValidator<T>` without another SDK base class.
- must follow [validator declaration and naming](../../../constructs/behavior/validator.md).
- must keep provider validators pure; persisted-state and transition checks follow [phase ordering](../validation.md#phases).
- must co-locate the validator with its validated concept.
- must write one `RuleFor` per rule, one chained call per line, with a blank line between rules.
- must use the provider's default message when it states the rule clearly.
- may supply a message when a format or domain constraint would otherwise be unclear.
- must use `nameof` for referenced member names.
- must extract a repeated pure check rather than repeat the same predicate across validators.
- must list nested validators outer-to-inner -- in a library its package `README.md`, elsewhere one `seealso` per
  nested validator -- and note there that extending a nested shape requires updating its validator.

### Nesting and primitives

Developer, 2026-12-09: "validators for primitive types is a bad thing" -- the SDK's assembly scan registers every
`AbstractValidator<T>`, internal ones included, so a validator of a primitive claims every value of that type.

- must validate an object member through its own `AbstractValidator<TChild>`, attached with `SetValidator` or
  `RuleForEach(...).SetValidator(...)`; the parent adds `NotNull()` on a required member, since a child validator
  skips `null`.
- must keep a check across a whole collection -- repeats, missing parents -- in the validator that owns the collection.
- must never write an `AbstractValidator<T>` for a primitive -- `string`, a number, a `Guid` -- whatever concept it
  carries: a post source key and a publisher key are both `IValidator<string>` to the container.
- must put a rule set for a primitive concept in a static `{Concept}ValidationExtensions` class in the validation
  package's `Extensions/` -- `KeyValidationExtensions.MustBeAPostSourceKey()` -- once two or more validators apply it;
  a domain rule set one validator uses stays inline.
- must move a generic rule -- one that names no domain concept: trimmed text, an address's form -- out of the domain's
  package even with one consumer: into the SDK, or a `to-extract` package bound for it; the caller keeps its own
  message with `.WithMessage(...)` (developer, 2026-12-09: "scfd shouldn't own abstract url validations").
- must let the parent decide cascade: each validator sets `RuleLevelCascadeMode` in its constructor, and a validation
  extension never calls `.Cascade()` -- it takes `IRuleBuilder<T, TProperty>`, so it can follow the parent's own rules
  (developer, 2026-12-09: "shouldn't the parent decide whether cascade or not").
- must not wrap a single provider rule (`Matches(pattern)`, `MaximumLength(n)`) in an extension -- the constant it
  reads is the reusable piece ([Lego grain](../../../../../../../lego-grain.md) § *Floor*).
- may give a primitive concept its own type (`PostSourceKey`) and then an `AbstractValidator` of that type.

---

## Registration

- must scan owning assemblies once at composition through `AddFluentValidatorsFromAssemblies`.
- must not hand-bind the SDK `IValidator<T>` or provider validator interfaces alongside that scan.
- may have multiple provider validators for one type; the adapter aggregates them.
- must register `AddMediatorValidatingInterceptor()` at the host. Request-type validators run before the handler, subject to [phase ordering](../validation.md#phases).
- must validate target-dependent inputs from the handler after resolving access. Register the validator for the payload or resolved input it checks.
- must register an output validator for the mediator's response type when it has [output constraints](../validation.md#endpoint-input-and-output).
- registration → [validation registration](../../../../../../../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.be/engineering/codebase/wow-two-sdk-beta-be/src/Foundation/Validation/ValidationServiceCollectionExtensions.cs).

---

## Projection

- must let `FluentValidationAdapter<T>` project rule codes and operands.
- must not hand-build `FieldError` when a provider validator already produced the failure.
- must implement `ISensitiveMembers` on validators whose operation must suppress a member's operands.
- must suppress all operands for such members, not only `PropertyValue`; lengths can disclose secret information.
- must never expose `PropertyValue` or duplicate `PropertyPath` through operands.
- must preserve provider placeholder keys; clients translate them when rendering.
- must not treat `PropertyName` as the member path when `.WithName()` supplies a display label.
- must use `.WithSeverity(Severity.Warning)` for advisory rules inside the same validator.
- projection API → [adapter source](../../../../../../../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.be/engineering/codebase/wow-two-sdk-beta-be/src/Foundation/Validation/FluentValidationAdapter.cs).

---

## Localization

- must map top-level messages through `IErrorMessageMapper` and field messages through `IFieldErrorMessageMapper`.
- must register custom mappers before `AddErrorHttpStatusMapping()` when overriding its `TryAdd` defaults.
- may use request-culture localization inside a rule message when code-based rendering is insufficient.
- must configure request localization before relying on `CurrentUICulture`.
- must not inject scoped localization state into a singleton mapper.
- current mapper lifetime and interfaces → [error mapping registration](../../../../../../../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.be/engineering/codebase/wow-two-sdk-beta-be/src/Web/ErrorMapping/ErrorMappingServiceCollectionExtensions.cs).
