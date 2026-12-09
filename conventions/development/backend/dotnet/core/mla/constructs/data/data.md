# Data components

*Last updated: 2026-12-09*

> The component kinds that carry data, with value or entity identity defined by their role.
> Purpose — a data component is inert until something reads it, which is why it is MLA rather than LLA.
> Use case — naming or declaring a type that holds rather than does.

## The kinds

| Kind | Carries |
|---|---|
| [entity](entity.md) | a table-mapped row, owning its identity |
| [value object](value-object.md) | values stored inside a row, owning no identity |
| [dto](dto.md) | a projection onto the wire |
| [api request](api-request.md) | the body one controller action binds |
| [application request](application-request.md) | the message a caller dispatches in-process |
| [result](result.md) | the carrier — a typed success or an `AppError` |
| [model](model.md) | what an operation produced, carried inside the result |
| [read projection](read-projection.md) | a raw read query's result shape, inside its repository |
| [constants](constants.md) | the class that owns a value's authority |
| [enums](enums.md) | a closed set of named options we own |
| [reference data](reference-data.md) | a set a third party owns, kept as a data file |
| [settings](settings.md) | the record a configuration section binds into |
| [options](options.md) | the record code fills -- defaults set for a caller's delegate, none for a module's build |
| [spec](spec.md) | declarative input consumed by behavior |
| [capabilities](capabilities.md) | supported operations, a kind of model |
| [entity configuration](../../domains/persistence/access/ef/entity-configuration.md) | an EF mapping for one entity |

---

## Shared rules

- declaration and documentation baseline →
  [language constructs](../../../lla/constructs/constructs.md) § *Data components*.
- must state its own accessor pair — `init` where nothing writes after construction, `set` where something does.
- must state a role-specific form or starter as an override of that baseline.
- must state role, location and declaration only; shape and flow belong to the domain that uses the type.
- must name a request's action with the standard word when it is one of five: `GetAll`, `GetById`, `Create`,
  `Update`, `Delete` — never `List`, `Fetch`, `Find`, `Add`, `Remove` or `Edit` (developer, 2026-11-29).
  It holds for every request type, each in its own name shape: `CodeGetAllQuery`, a broker's `OlxGetAllRequest`.
- may use another verb only for an action outside the five — `Publish`, `Approve`.
