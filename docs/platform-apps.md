# WoW 2.0 — Platform Apps, In Order

*Last updated: 2026-11-29 01:45 PM*

> The order the wow-two platform apps get built and shipped — one list to focus on, top down. Scope: the internal
> apps every product stands on (ops, observability, backbone services). Products and ventures live in the
> ventures registry; the SDKs are not apps — they grow with every app ([dev cycle](../conventions/development/dev-cycle.md)).
> Why each brick exists and build-vs-buy: [platform roadmap](platform-roadmap.md) · forms: [platform model](platform-model.md).
> Open cross-cutting choices, ranked: [platform decisions](platform-decisions.md).

## Rules

- must ship the top unshipped app (its ship gate below) before starting the next app's own repo.
- may build a later app's client side in the SDK early when a shipping app needs it — the `/reporting` client
  landed 2026-09-29 ahead of Feedbacks.
- must route SDK gaps any app hits to the SDK at once — [dev cycle](../conventions/development/dev-cycle.md)
  § SDK change loop — never queue them behind the next app.
- must change the order only on the developer's decision, recorded under *Decisions*.

---

## Order

| # | App | Repo | What it is | State 2026-09-29 (rows 1 and 8: 2026-10-19; 2 and 3: 2026-10-21; 16: 2026-10-24; 17: 2026-10-25; 4: 2026-10-29; 18: 2026-11-20; 19 and 20: 2026-12-03) | Ship gate | Needs |
|---|---|---|---|---|---|---|
| 1 | **Wheelhouse** | `wow-two-platform.wheelhouse` | deploy + ops control plane: products, servers, domains, deploys | v0.5 in progress: platform model built; infrastructure automation planned | a product deployed to a VPS from it, with rollback, domain and live logs | — |
| 2 | **Identity** | `wow-two-sdk-beta.identity` | own user store, OIDC provider, hosted sign-in, admin console; three forms ([spec](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.identity/blob/main/product/product.md)) | SDK identity steps 1–9 done; no OIDC server; Ocharo first | two apps sign in through it | 1 |
| 3 | **Files** | `wow-two-sdk-beta.files` | files domain: storage, uploads, transforms, compression, shares, delivery, icons; per-owner instances + a shared files host ([spec](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.files/blob/main/product/product.md)) | scaffolded 2026-10-26, private until v0.1; spec and [analysis](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.files/blob/main/engineering/research/files-analysis-2026-10/files-analysis-2026-10.md) in the repo | two apps store and serve files through it | 2 |
| 4 | ~~Secrets Vault~~ | `wow-two-platform.secrets-vault`, archived | merged into Wheelhouse's built-in vault | shipped in Wheelhouse v0.5; repository archived 2026-10-29 | — | — |
| 5 | **Feedbacks** | `wow-two-platform.feedbacks` | incident reports → issues; triage inbox ([spec](../ideas/feedbacks-spec.md)) | client in the fe sdk `/reporting`; app not started | one app's Report button lands grouped reports in its inbox | 1 |
| 6 | **Logs** | `wow-two-platform.logs` | structured log store + `/logs` viewer, search by trace id ([analysis](../ideas/logging-analysis.md)) | SDK emits OTel; no store | Feedbacks issue → one click → the request's log lines | 1 |
| 7 | **Monitoring** | `wow-two-platform.monitoring` | uptime and health checks, Telegram alerts, domain/SSL expiry; dashboards bought (Grafana/SigNoz) | Wheelhouse spec P3 only | a downed product or expiring domain alerts before a user notices | 1, 6 |
| 8 | **Pipelines** | `wow-two-platform.pipelines` | reusable GitHub Actions: build · test · pack · publish · deploy | `v0.8.1` shipped; Wheelhouse, the canary and Ocharo call it | every active repo runs the shared workflows | — |
| 9 | **`wow` CLI** | new | `wow new` / `wow add <brick>` over `product-template` + `create-repo` | template + skill | a new product from zero to deployed in one command | 1, 8 |
| 10 | **Notifications** | new | multi-channel: email · Telegram · push · in-app (build thin or wrap Novu) | email + Telegram in the SDK | one app sends through every channel from one call | 2 |
| 11 | **Audit Log** | new | standalone audit trail, harvested from the vault's hash chain | inside Wheelhouse's vault | a second app writes and verifies its trail | 1 |
| 12 | **Admin** | new | turnkey per-product back-office on the fe sdk + Identity | — | one product's admin built from it | 2 |
| 13 | **Docs site** | new | the platform's knowledge site (Starlight / Docusaurus) | — | conventions + SDK docs published | — |
| 14 | **FlowDeck** | new | visual request-flow debugger over live traces ([spec](../ideas/flowdeck-spec.md)) | idea | one backend's flows browsable live | 6 |
| 15 | **AI Gateway** | `wow-two-platform.templates.ai` | shared LLM proxy: keys, routing, caching | skeleton | two apps share keys and a cache through it | 1, 2 |
| 16 | **Events** | `wow-two-sdk-beta.events` | shared event catalog, sources and harvesting, per-organization tracking; three forms ([spec](../ideas/events-service-spec.md)) | image v0.1.8 on `events-dev`, NuGet `10.0.3-beta`, npm `0.0.3`; Desk reads it | two products track events through it | 2, 17 |
| 17 | **SCFD** | `wow-two-sdk-beta.harvest` | Source Collection and Feed Delivery. Scheduled pipelines capture, normalize and deliver records ([spec](../ideas/harvest-service-spec.md)) | v0.1.11 released; adapters `v0.1.6` on `harvestadapters-dev` | Events and one other product receive harvested records | 15 |
| 18 | **Locations** | `wow-two-sdk-beta.locations` (new) | shared places domain: resolves a place through Yandex and Google search and returns map pins for both, flags any place neither finds, and keeps a curated custom locations list every product reads; the UZ address-matching depth is in [uz-geocoder-spec](../ideas/uz-geocoder-spec.md) | idea 2026-11-20 (developer: "many products will need location anyway") | SCFD's processed cards and Ocharo's event cards show pins from it, and an unresolved place lands on the custom list | 16, 17 |
| 19 | **Browser** | `wow-two-sdk-beta.browser` | engine-independent browser automation: one contract over PuppeteerSharp and Playwright, stealth, sessions, HTML to PNG/PDF rendering ([spec](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.browser/blob/main/product/product.md)) | v0.4 closed locally 2026-12-03; repo private, NuGet unpublished | SCFD and Ocharo read and render pages through it | — |
| 20 | **ORE** | `wow-two-sdk-beta.ore` | Outbound Request Execution for HTTP requests and page retrieval. Handles challenge detection, direct/proxy/IP-lease/browser routes, sessions, robots and an opt-in 2Captcha broker ([spec](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.ore/blob/main/product/product.md)) | v0.4 closed locally 2026-12-03; SCFD's fetching extracted, SCFD not re-pinned yet | SCFD fetches through it | 19 |

---

## Naming

### Rule

- must name a platform service for its function.
- must use a plural noun for countable entities or a mass noun for an uncountable domain when one noun covers the function.
- must keep brands for products and ventures — ForeverPin, Pose Coach, Ocharo: customers see them, and a brand
  carries a domain and a trademark → [brand naming and domains](../conventions/marketing/brand-naming-and-domains.md).

### Descriptive initialisms

- may shorten a multi-part function to a descriptive initialism read letter by letter. SCFD stands for Source Collection and Feed Delivery.
- must choose the plain-language expansion first, using the service's durable responsibilities.
- should use three to five letters and check the platform catalog for names that users could confuse with it.
- must use uppercase initials in display names, logos and solution filenames. Expand the name on first use in introductory docs.
- may append a role to a related repo or solution, as in SCFD Adapters and `SCFD.Adapters.BackendServices.slnx`.

### Identifiers

`{name}` is the lowercase slug. `{Name}` is the PascalCase identifier for projects and namespaces.
For a new service named with an initialism, use lowercase for its slug, uppercase in its solution filename and
[PascalCase for C# symbols](../conventions/development/backend/dotnet/core/lla/notation/naming/naming.md#acronyms).
SCFD uses `SCFD.BackendServices.slnx` alongside the existing `harvest` deployment ID and `Harvest` package names.

| Part | Pattern | Example |
|---|---|---|
| repo | `wow-two-platform.{name}`; a domain repo `wow-two-sdk-beta.{name}` | `wow-two-platform.deployments` |
| code dirs | `{name}.backend-services/` · `{name}.frontend-services/` | `deployments.backend-services/` |
| solution, projects, tests | `{Name}.BackendServices.slnx` · `{Name}.{Layer}` · `{Name}.Tests.{Tier}` | `Deployments.Api` |
| workspace packages | `@{name}/{app}` | `@deployments/web` |
| NuGet ids, namespace root | domain repo: `WoW2.Sdk.Beta.Be.{Name}.{Layer}` · `WoW.Two.Sdk.Beta.Be.{Name}` | `WoW.Two.Sdk.Beta.Be.Files` |
| npm package | domain repo: `@wow-two-beta/fe-{name}` | `@wow-two-beta/fe-files` |

- must take each part from its owning rule:
  [ecosystem naming](../conventions/development/repo/structure/repo-structure.md#ecosystem-naming),
  [slug](../conventions/development/repo/structure/repo-structure.md#slug),
  [repo naming](../conventions/development/repo/structure/repo-structure.md#naming),
  [workspace](../conventions/development/frontend/shapes/app/architecture/workspace.md#ownership),
  [domain naming](../conventions/development/repo/structure/domain-structure.md#naming).
- must give every identifier another repo references the org root — NuGet ids, their namespaces, npm packages;
  a bare `Identity` root in a consumer is shadowed by the consumer's own `…Identity` namespaces.
- may keep the bare `{Name}` only on projects that never leave the repo — host, layers, tests — as `Files.Api` does.
- must place the feature the app is named for at each layer's root — `Deployments.Domain/Entities/`, never
  `Deployments.Domain/Deployments/`.
- must not name a namespace segment or type `{Name}` inside `{Name}.*` — inside `Deployments.Application`, a
  `Deployments` segment shadows the root and `Deployments.Domain.…` fails with CS0234.

### Renames

Confirmed by the developer 2026-10-27; the renames run later, under `app-t-008` in [tasks](../system/planning/planning-board.md).

| # | App | New name | Note |
|---|---|---|---|
| 1 | Wheelhouse | `deployments` | the developer's example; holds only if products, servers, domains and the built-in vault count as deploy targets |
| 13 | Docs site | `wiki` | — |
| 14 | FlowDeck | `flows` | the request flows it draws |
| 15 | AI Gateway | `ai` | mass noun; `models` would clash with every app's `Models` folders |
| 9 | `wow` CLI | — | open: a command, not a hosted app; whether the rule covers it is undecided |
| — | — | `repositories` | new app: wow2's own repos — organizations, the apps in them, boards, issues and PRs; no row in *Order* yet |

- must coordinate repository and integration ID changes under `app-t-008`.
- must not rename Wheelhouse before its self-deploy burn-in ends 2026-10-31; the rename touches:
  - the GitHub repo `wow-two-platform.wheelhouse` and the `Wheelhouse.*` namespaces
  - the `/srv/wheelhouse` host paths and the `wheelhouse-deploy` host user
  - the tailnet hostname and the GitHub OAuth app
  - the `WHEELHOUSE_*` env vars and the self-deploy scripts
- already functional, unchanged: Identity, Files, Feedbacks, Logs, Monitoring, Pipelines, Notifications, Events,
  Audit Log, Admin.

---

## Backbone — not queued

- the be sdk (`wow-two-sdk-beta.be`) and the fe sdk (`wow-two-sdk-beta.fe`) are the substrate; they move with every app.
- infra bought, not built: Traefik (gateway), GHCR, Cloudflare, Porkbun, Hetzner — wrapped by Wheelhouse.

---

## Deferred — buy on a named trigger

| Capability | Trigger | Pick |
|---|---|---|
| Billing / metering | a product earns money | Stripe (+ Lago) |
| Durable workflows | an app needs async sagas beyond the SDK messaging layer | Temporal |
| Search | an app outgrows Postgres full-text | Meilisearch |
| Product analytics | a product needs funnels | Plausible / Umami via Wheelhouse |
| Developer portal | the registry doc + CLI stop scaling | Backstage |

---

## Legacy apps — decide, not ranked

- `Feedback.Analyzer`, `DDLParser`, `StudyMate`, AirBnb clone — still in the old `WoW-2-0-Projects` org; migrate
  into `wow-two-apps` or archive, one decision each.

---

## Decisions

- 2026-09-29 — developer set #1 Wheelhouse, #2 Secrets Vault; Feedbacks, Logs and Monitoring follow as the
  observability set, then the backbone services.
- 2026-10-21 — developer chose to build Identity (own store; Ocharo first, phone + Telegram bot code) and
  File Storage, each in the three [capability forms](../conventions/development/capability-forms.md), and moved
  them to #2 and #3, right after Wheelhouse.
- 2026-10-21 — Identity: OpenIddict for the protocol on the SDK's own store; one instance per owner, Ocharo
  running its own; one person per instance with roles per organization and app permissions as claims.
- 2026-10-24 — developer chose to move Ocharo Desk's Events into a shared SDK module now (Form 1), with the
  service form once a second product tracks events.
- 2026-10-25 — developer chose one standardized Harvest service for every scheduled capture, grown from
  ListingShelf; Events consumes it, and the Events service is built in its own WoW2 chat.
- 2026-10-25 — File Storage runs one instance per owner: WoW2's own instance serves Harvest's captures and the
  Events catalogs' media; each product (Ocharo) keeps its own for its media.
- 2026-10-25 — D4: every Identity code channel is configuration per instance and client — own bot, Telegram
  Gateway, SMS, email — worded by the SDK message formatter in `uz`, `ru` and `en`.
- 2026-10-25 — the SDK splits into one repo per domain (be + fe library, service, Docker), Identity first; seams
  that core and a domain share live in a kernel package `WoW2.Sdk.Beta.Be.Abstractions` in the core repo; a
  domain's spec and analysis live in its repo, the hub keeps a pointer.
- 2026-10-26 — File Storage leaves the be sdk for its own domain repo; beside the per-owner instances, a shared files
  host runs the same image for many products, to start a product without its own storage server and to migrate
  files; D7: files go out publicly through share links behind gates (password, expiry and more). Analysis:
  [files analysis](https://github.com/wow-two-sdk-beta/wow-two-sdk-beta.files/blob/main/engineering/research/files-analysis-2026-10/files-analysis-2026-10.md).
- 2026-10-26 — the files domain is named `files` (`wow-two-sdk-beta.files`, `WoW2.Sdk.Beta.Be.Files.*`,
  `@wow-two-beta/fe-files`); every analysis point confirmed; Ocharo starts on the shared files host, and its first
  test migration runs through a Wheelhouse migration module.
- 2026-10-27 — developer chose functional names for platform apps — `deployments`, `repositories`, `wiki` — over a
  brand per app; products and ventures keep brands. Renames of brand-named apps stay proposed → [Naming](#naming).
- 2026-10-27 — developer confirmed the renames, to run later (`app-t-008`); `repositories` manages wow2's own repos:
  organizations, the apps in them, boards, issues and PRs.
- 2026-10-29 — Secrets Vault lives on as Wheelhouse's built-in vault (shipped v0.5); its repository is archived.
