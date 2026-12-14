# Options

*Last updated: 2026-12-15*

> Applying [options](../constructs/data/options.md#keys) during component setup or an individual call.

## Location

- must use the construct's [location](../constructs/data/options.md#location).

---

## Declaration

- must use the construct's [declaration](../constructs/data/options.md#declaration).

---

## Content

- must name and document each member for the behavior it steers, including its unit and valid range.
- must give an omittable member a usable default -- a module's Options takes none; its build sets every member.
- must not give a `required` member a default that defeats its must-supply contract.
- must keep values no caller changes in [constants](constants.md).

---

## Registration

Use this section for [DI registration options](../constructs/data/options.md#di-registration-options).
For a single invocation, use [per-call options](../constructs/data/options.md#per-call-options).

- must take optional configuration as `Action<T>? configure = null`.
- must choose how to apply the configured value
  - setup only — invoke the delegate and apply the values inside `Add*`
  - rule-free shared knobs — construct, invoke the delegate, `TryAddSingleton(instance)`
  - validated knobs — `AddValidatedOptions<T>(configure, validate)`
  - cross-registration composition — the options pipeline, preserving `PostConfigure` order
  - module configuration a host section can change -- `AddModuleOptions<TOptions, TSettings>(section, build, configure)`
    -> [constructs](../constructs/constructs.md#module-configuration)
- must supply actual rules in the validated helper's callback; an empty callback validates no domain constraint.
- must validate the final composed value at startup when a composition has constraints.
- must expose a shared value as `T`; the registration projects `IOptions<T>.Value` when it uses that pipeline.
- must not mutate the shared value after registration or resolution.
- must take a must-supply value as an explicit registration parameter and validate the configured result.
- must not rely on `required` inside the options pipeline; it constructs the value without object-initializer checks.
- must not declare `required` on a pipeline-created type; express the obligation in its validation rules
  -- except a module's Options, which its build creates with an object initialiser.
- must leave configuration-section binding to [settings](settings.md#registration).

```csharp
var naming = new SqlNamingOptions();
configureNaming?.Invoke(naming);
services.TryAddSingleton(naming);
```

- must use the shipped [validated registration helpers](../../../../../../../workbench/wow-two-sdk-beta/wow-two-sdk-beta.be/engineering/codebase/wow-two-sdk-beta-be/src/Foundation/Options/OptionsRegistrationExtensions.cs)
  for fill/bind, validation, startup checking and projection.
