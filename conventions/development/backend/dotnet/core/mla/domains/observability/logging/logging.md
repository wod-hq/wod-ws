# Logging

*Last updated: 2026-12-15*

> What each backend construct logs, at which level and in which shape, whatever the provider.
> Use case — adding an event, or deciding whether a type logs at all; host and sink wiring →
> [serilog](../serilog/serilog.md).

## Placement

- must log a fact in the type that decides it; a fact the caller gets back in a return value is the caller's.
- failure recording, once at its handling boundary → [observability contract](../observability.md#contract).

### Repository

- must not log a single-entity write -- its outcome returns to the caller, its failure to the boundary.
- must log one summary per range write at `Debug`, across all its SQL groups: `EntityType`, a count per action,
  `RejectedCount`, `FailedCount`, `ElapsedMs` (developer, 2026-12-15: "logging in all important places, like repo
  methods").
- must log it after its own commit; inside a caller's transaction, once SQL returns -- the
  [operation owner](#operation-owner) reports what committed.
- must count by `UpsertActionType` -- `InsertedCount`, `UpdatedCount`, `UnchangedCount` -- and only actions the write
  proved; zero affected rows never proves `Unchanged`.
- must count in `RejectedCount` the items `ValidationProcessingMethod = PerItem` skipped, and in `FailedCount` the
  writes `WriteProcessingMethod = PerItem` skipped.
- must not log a skipped item -- the result returns each one, by input position, to the caller.
- must not log a range that failed whole under `RangeProcessingMethod.Atomic` -- its error returns to the caller.
- must log a stored row a read skips, or a fallback it takes, at `Warning`: the row's id, never its content.
- must not log any other read.
- must leave SQL text and its parameters to the data provider's own events.

```csharp
// ✅ one Debug summary per range write, across all its SQL groups
LogRangeUpserted(nameof(ContentSourceEntity), inserted, updated, unchanged, rejected, failed, elapsedMs);

[LoggerMessage(EventId = 2101, Level = LogLevel.Debug, Message = "{EntityType} range upserted: {InsertedCount} "
    + "inserted, {UpdatedCount} updated, {UnchangedCount} unchanged, {RejectedCount} rejected, {FailedCount} failed"
    + " in {ElapsedMs}ms")]
private partial void LogRangeUpserted(string entityType, int insertedCount, int updatedCount, int unchangedCount,
    int rejectedCount, int failedCount, long elapsedMs);

// ❌ one Information line per item, the item's content in the text
logger.LogInformation($"Upserted source {source.Name} at {source.Url}");
```

### Operation owner

- must log one summary per logical operation -- a sync, an import, a pass that wrote -- in the type that runs it,
  once its outcome is known, across every range write in it.
- must log it at `Information`, raised to `Warning` when the operation skipped an item unexpectedly or degraded.
- must not log it on a request path -- the response carries the outcome, the repository's summary the detail.
- must count every action it knows -- the repository's counts plus `RetiredCount` and `RestoredCount` -- and
  its `ElapsedMs`.
- must log a skipped item at `Warning` when the skip was unexpected, else at `Debug`: `InputIndex`, `ItemKey`,
  `Reason`; capped → [noise](#noise).
- must log an item only when the result ties the failure to that input -- a multi-row command's failure names none.
- must tell a skipped input from a retained stored row in `Reason`.
- must report only the outcome it proved, with the `Phase` a failure stopped in:

| Evidence | Reports |
|---|---|
| a failure before the transaction | the `Phase` and the rejection, never a rollback |
| a confirmed rollback -- a hook veto, a deferred check at commit | one rolled-back operation, zero writes committed |
| `WriteProcessingMethod = PerItem` failing partway | only the writes it proved; a failed group can leave rows committed |
| a connection lost during commit | an unknown outcome; reconcile by key before a replay or blaming an input |

### Client

- a failure it returns → [results](#results); its diagnostics travel in the error's
  [metadata](../../../components/result.md#error).
- must not log a successful call above `Debug`; call counts and latency are metrics → [otel](../otel/otel.md).
- transport retries → [retry](#retry).

### Broker

- must log a degradation it decides -- a stale fallback, an empty result, a skipped provider -- once, at `Warning`,
  with the provider operation and `Reason`.
- must not log a cache hit above `Debug`.

### Handler

- must not log its own start or end -- `AddMediatorLoggingInterceptor()` traces each request at `Debug` →
  [mediator](../../messaging/mediator/mediator.md#capabilities).
- must log a side effect it absorbs after the commit -- a failed hook or notification -- at `Warning`.
- must log an operator action that changes how the system runs at `Information`, with the operator's `UserId`.

### Controller

- must not log a request, its result or its failure -- it dispatches, and the HTTP boundary records a failure →
  [results](#results).

### Background service

- must log its start once at `Information` with its effective switch and interval; a disabled one logs that it is off.
- must log an idle pass at `Debug`; a pass that wrote is an [operation owner](#operation-owner).
- must log a failed pass in the loop, naming what happens next -- `; retrying in {DelayMs}ms`; repeats →
  [noise](#noise).
- must not log a periodic job's state or a failed pass -- `AddPeriodicJob` logs both →
  [host configuration](../../../../../shapes/service/platform/startup/host-configuration.md#background-work).

### Startup step

- must log a step that completes at `Information` with its `ElapsedMs` -- a warm-up; a step that writes, a sync or
  a seed, is an [operation owner](#operation-owner).
- must not log a failure that aborts startup -- the outer host boundary records it →
  [serilog](../serilog/serilog.md#startup).
- must log an optional step's failure once, at `Warning`, naming what the host serves without.

### Retry

- must not log an HTTP retry -- the SDK resilience pipeline emits each attempt →
  [http](../../integrations/http/http.md#resilience).
- must log each attempt a hand-written retry schedules, at `Warning`: `Attempt`, `MaxAttempts`, `DelayMs`,
  `ExceptionType`.

---

## Failures

### Exceptions

- must pass an exception as the event's exception argument, never in the template or a property.
- must not log an exception and then rethrow it, wrap it or return it as a failure -- the boundary logs it again.
- must log an exception a `catch` absorbs -- that `catch` is its handling boundary.
- may absorb without an event only in a `Try` contract that maps a parse exception to `false` or `null`.
- must keep an exception's message out of every sink -- console, file, span, `causeChain` -- nested exceptions
  included: the provider renders an exception as its type and stack trace, and a host test proves it
  (developer, 2026-12-15).
- must not log an `OperationCanceledException` from the host's or the caller's token above `Debug`; a timeout is a
  failure and logs as one.

```csharp
// ❌ the boundary records the same failure again
catch (Exception error) { logger.LogError(error, "Save failed"); throw; }

// ✅ the catch that keeps the loop alive is the boundary: one event, and what happens next
catch (Exception error) when (!stoppingToken.IsCancellationRequested) { LogPassFailed(error, delayMs); }
```

### Results

- must not log a `Result` failure where it is produced or passed on.
- must record a returned failure through `ErrorRecordingService.Record` at its handling boundary -- the HTTP
  response, a work item's final drop, a startup step, a message's acknowledgement, a CLI exit.
- must record from the typed `AppError`, never from `IResult.IsSuccess` alone -- the flag carries no reason.
- must record once per operation outcome -- never per retry attempt or per skipped item.
- must not rely on `AddMediatorLoggingInterceptor()` to record a failure -- it logs at `Debug` and marks the span.
- must log a failure a caller absorbs -- an item dropped, a default used -- once, at the level its nature takes →
  [levels](#levels).

---

## Levels

- must log at `Critical` only when the host cannot serve or data integrity is at risk.
- must log at `Error` a defect, or an exhausted operation someone has to act on.
- must log at `Warning` work done degraded or retried -- an unexpected skip, a fallback, a retry, a protective
  auto-off.
- must log at `Information` a state change worth keeping -- a start, an operation that wrote, an operator action.
- must log at `Debug` flow detail -- a request's start and end, a range write, an expected rejection, an idle pass.
- must not log at `Trace` -- `Debug` is the floor.
- must leave a recorded failure's level to `ErrorRecordingService`, which maps it from the error's nature.

---

## Declaration

### Form

- must declare every event as a `[LoggerMessage]` partial method, never through `LogInformation` and its siblings.
- may write through the provider's static logger only before the host's DI exists →
  [serilog](../serilog/serilog.md#startup).
- must take the logger from the primary constructor's `ILogger<T>` -- the generated method then takes none.
- must place the methods last in the class that logs, as `private partial void Log{Event}(…)`.
- must move them to an `internal static partial class {Domain}LogExtensions` when the class is generic or static,
  or when 2 types share an event -- implementations of one contract share one declaration.
- must name an extension method `{Event}`, without `Log` -- `logger.PeriodicJobFailed(…)`.
- must name `{Event}` as subject plus past-tense verb -- `RangeUpserted`, `ItemSkipped`, `PassFailed`.
- must state `Level` in the attribute; a computed level drops it and arrives as a `LogLevel` parameter.
- must not write `SkipEnabledCheck = false` →
  [attribute defaults](../../../../lla/constructs/attributes.md#defaults-required).
- may check `IsEnabled` first only when building an argument costs more than the call (`CA1873`).

Platform behavior:
[source generation](https://learn.microsoft.com/en-us/dotnet/core/extensions/logging/source-generation),
[library guidance](https://learn.microsoft.com/en-us/dotnet/core/extensions/logging/library-guidance).

### Category

- must inject `ILogger<T>` of the class that logs, never another type's.
- must create a static class's logger once, through `ILoggerFactory.CreateLogger(typeof(T))`.
- must inject `ILoggerFactory` only into a type that builds loggers for the types it creates.
- must not create a logger per call or per item.
- must not type a category string -- level overrides match the namespace path the type gives.

### Enforcement

- must build every backend project with `CA2254` and `CA2017` as errors.
- must build with `CA1727`, `CA1848` and `CA1873` as warnings until the project has no violation, then as errors.

---

## Templates

### Message

- must keep the template a constant -- never interpolate or concatenate a runtime value into it (`CA2254`).
- must write a fragment, subject first, past tense, no trailing period -- `Periodic job {Job} failed a pass`.
- must name what happens next after a semicolon when a reader has to act -- `; the next pass runs on schedule`.
- must carry every parameter as a placeholder, except the logger, a `LogLevel` and the exception.
- must not put an exception's message, a payload or a rendered object in the template.

### Properties

- must name a placeholder in PascalCase after its camelCase parameter -- `{RunId}` from `runId` (`CA1727`).
- must qualify every property with its subject -- `{PostId}`, never `{Id}`; a log store shares one namespace.
- must give one meaning one name in every event -- the shared names below.
- must name an identifier `{Subject}Id` and a declared key `{Subject}Key` → [keys](../../../../../../../keys.md).
- must end a count in `Count` -- `{RejectedCount}`, never a plural noun (`{Rows}`).
- must log a duration as a number of milliseconds ending in `Ms` -- `{ElapsedMs}`, `{DelayMs}`; never a `TimeSpan`.
- must end a size in `Bytes`, a percentage in `Percent`, a UTC time in `AtUtc`.
- must log an input's position as a zero-based `InputIndex`, apart from its `ItemKey`.
- must log a phase, an outcome or a reason as an enum value, never free text.
- must log an enum as itself, never its number, and a type as its name -- `{EntityType}` from `nameof(…)`.
- must not destructure an entity, model or DTO (`{@Model}`) -- log its id.

| Name | Holds |
|---|---|
| `EntityType` | the entity type a write stores |
| `InputIndex` · `ItemKey` | a skipped item's zero-based input position · its declared key |
| `InsertedCount` · `UpdatedCount` · `UnchangedCount` | items per `UpsertActionType` |
| `RetiredCount` · `RestoredCount` | stored rows an operation retired · restored |
| `RejectedCount` · `FailedCount` | items a `PerItem` range skipped: invalid · failed to write |
| `SuppressedCount` | item events a cap held back |
| `ElapsedMs` | an operation's wall time |
| `Phase` · `Outcome` · `Reason` | where an operation stopped · what it proved · why an item or a call fell back |
| `Attempt` · `MaxAttempts` · `DelayMs` · `FailureCount` | a retry, a backoff |
| `ErrorType` · `ExceptionType` | an `AppErrorType` · an exception's type name |
| `RunId` · `WorkItemId` · `MessageId` | scope ids → [correlation](#correlation) |

```csharp
// ✅ constant fragment, qualified names, milliseconds as a number, the consequence last
[LoggerMessage(EventId = 1201, Level = LogLevel.Warning,
    Message = "Capture step failed ({ExceptionType}), attempt {Attempt} of {MaxAttempts}; it retries in {DelayMs}ms")]
private partial void LogStepRetried(string exceptionType, int attempt, int maxAttempts, long delayMs);

// ❌ interpolated, an exception's text, a TimeSpan, an id without its subject
logger.LogWarning($"Step failed for {id}: {error.Message}, retry in {delay}");
```

Platform behavior: [Serilog message templates](https://github.com/serilog/serilog/wiki/Writing-Log-Events).

---

## Event ids

- must give every event an explicit `EventId`, unique within its owner -- Core, a domain repo or a product.
- must keep an allocation table in the owner's lead doc: one row per range, with its area and its retired ids --
  an area may hold several disjoint ranges, a single id included.
- must take a new event's id from its area's ranges, and add a range to the table before its first id.
- must keep a shipped event's id and name; retire an id, never give it to another event -- the table keeps it reserved.
- must not give 2 declarations one id -- implementations of one contract share one declaration → [form](#form).
- must fail CI in the owner's repository on a duplicate id, an id outside the table's ranges, or a retired id in use.

---

## Data

- must fill a property only with an id, a declared key, a count, a duration, a size, an enum value, a type name or
  text our error catalogue authored.
- must not log a secret, personal data or content, whole or in part -- a token, an email, a post, a response body →
  [secrets](../../../../../../../../security/secrets/secrets.md).
- must log an opaque id in place of what it names -- `{UserId}`, never the email.
- must log a route template or a provider operation in place of a URL -- never its path or query string.
- must not log `AppError.Metadata` whole -- name each field taken from it.
- may log a classified value only through a redactor a host test proves in every sink the host writes to.

Platform behavior: [data redaction](https://learn.microsoft.com/en-us/dotnet/core/extensions/data-redaction).

---

## Correlation

- must not add `TraceId` or `SpanId` as a property -- every event takes both from `Activity.Current`.
- must run each background unit -- a claim, a pass, a message -- inside its own `Activity` → [otel](../otel/otel.md).
- must open one scope per unit with its ids, as a dictionary -- the scope carries them where no `Activity` exists.
- must not repeat a scope's id in an event inside it.
- must show level, category, event id, `TraceId` and the unit's scope ids in every human-readable sink; never the
  whole property or scope bag.

```csharp
// ✅ one scope per claim; every event inside carries RunId and WorkItemId
using var scope = logger.BeginScope(new Dictionary<string, object?>
{
    ["RunId"] = claim.Item.RunId,
    ["WorkItemId"] = claim.Item.WorkItemId,
});
```

Platform behavior:
[log correlation](https://github.com/open-telemetry/opentelemetry-dotnet/blob/main/docs/logs/correlation/README.md).

---

## Noise

- must not log at `Information` per item or per request inside a loop -- log the loop's summary.
- must cap item events at 20 per operation, across all its groups, and carry the rest as `SuppressedCount` in its
  summary.
- must log a failure that repeats in a loop on its first occurrence and on each backoff change, then at most once a
  minute per job or source and reason, with its `FailureCount`.
- must log a recovery once, at `Information`, with the `FailureCount` it ends.
- must log a terminal failure -- an exhausted retry, a stopped loop -- whatever the cap.
- must report a per-call reading -- a quota, a latency -- as a metric, and log only a threshold it crosses.

---

## Tests

- must test the event of every failure a type absorbs -- `EventId`, `Level` and properties -- through
  `FakeLogger<T>` or `FakeLogCollector` from `Microsoft.Extensions.Diagnostics.Testing`.
- must not assert on the rendered message there -- the text may change; the id and properties may not.
- must assert a failure crossing layers is recorded once -- one recorder event, one `errors_total` increment.
- must check rendered output for a planted secret or content marker in a host test with the configured provider --
  console, file, startup file and span.
- correlation in the configured sink → [observability verification](../observability.md#verification).
- must pass `NullLogger<T>.Instance` where a test asserts nothing about logs.
- must not hand-write a capture logger -- `FakeLogger<T>` covers it.
- may share assertions and a real-host fixture through the SDK's `Testing` package.

```csharp
// ✅ the event, its level and a property -- never the rendered text
var logger = new FakeLogger<ContentSourceSyncService>();
// … a sync with one invalid declaration
var skipped = logger.Collector.GetSnapshot().Should().ContainSingle(record => record.Id.Id == 2102).Which;
skipped.Level.Should().Be(LogLevel.Warning);
skipped.GetStructuredStateValue("ItemKey").Should().Be("bbc-news");
```

Platform behavior: [fake logging](https://www.nuget.org/packages/Microsoft.Extensions.Diagnostics.Testing).
