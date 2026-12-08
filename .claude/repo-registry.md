> **Generated** from the hubs' `catalog.yml` files (wow2's, then each hub its `hubs` lists) by `scripts/gen-repo-registry.py` — edit the owning hub's catalog, then regenerate.
>
> **Usage:** This is a lookup table. Do NOT read these files or repos proactively.
> Only access a repo when the current task specifically requires it.
>
> **Path:** wow2 repos live under `workbench/{org}/` — e.g. `workbench/wow-two-sdk/wow-two-sdk.language.core/`; folder name = org name (1:1). Ventures, client work and Ocharo sit in the owner folders `workbench/maxs-projects/` and `workbench/mfts-projects/` at each entry's `local` — [workbench layout](../conventions/development/repo/layout/workbench-layout.md).

# Repo Registry

*Last updated: 2026-12-08*

All repos use the naming convention: `{org}.{domain}[.{subdomain}]`, lowercase, dot-separated. Repo prefix matches org name exactly.

## wow-two (core)

Org: [github.com/wow-two](https://github.com/wow-two) — core identity: vision, roadmap, standards, org-wide GitHub config.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two.refinement` | Refinement doc, vision, current state | Active | Prototype |
| `wow-two.roadmap` | Project roadmap and milestones | Active | Prototype |
| `wow-two.standards` | Ecosystem-wide enforceable standards + ADRs | Active | Prototype |
| `.github` | Org-wide GitHub config (templates, profiles) | Active | Prototype |

Also under `workbench/wow-two/`: `wow-two-modular-library-analysis.md` — historical analysis, loose file awaiting a future home repo.

## wow-two-meta (off-ecosystem)

Org: [github.com/wow-two-meta](https://github.com/wow-two-meta) — docs adjacent to but not part of the wow-two ecosystem: personal career strategy, legacy archives.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-meta.career-strategies` | Career strategy docs (personal, not ecosystem) | Active | Prototype |
| `wow-two-meta.legacy.core` | Legacy core code (pre-migration) | Archive | Prototype |
| `wow-two-meta.legacy.old-core` | Old core, formerly `WOW2.Core---Old` | Archive | Prototype |

## wow-two-platform (internal infra)

Org: [github.com/wow-two-platform](https://github.com/wow-two-platform) — pipelines, DI, comms, data access. Not for external consumers.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-platform.pipelines` | Shared GitHub Actions: every product's reusable build-and-publish workflow and the release generator ([delivery pipeline](../docs/delivery-pipeline.md) D7) | Active | Prototype |
| `wow-two-platform.core.di` | DI configuration helpers | Active | Prototype |
| `wow-two-platform.core.app` | Base application setup | Active | Prototype |
| `wow-two-platform.core.exceptions` | Exception handling patterns | Active | Prototype |
| `wow-two-platform.core.validations` | Validation utilities | Active | Prototype |
| `wow-two-platform.comms.infra` | MediatR (in-process) + MassTransit (distributed) — don't confuse them | Active | Prototype |
| `wow-two-platform.data.relational` | Relational DB patterns (EF Core) | Active | Prototype |
| `wow-two-platform.data.transport` | Data transportation | Draft | Prototype |
| `wow-two-platform.storage.cache` | Caching abstractions | Active | Prototype |
| `wow-two-platform.docs.api` | API documentation generation | Draft | Prototype |
| `wow-two-platform.templates.ai` | AI capability templates | Draft | Prototype |
| `wow-two-platform.main` | Main platform assembly | Active | Prototype |
| `wow-two-platform.design-patterns` | Common design patterns | Active | Prototype |
| `wow-two-platform.contrimap` | POCO mapping | POC | Prototype |
| `wow-two-platform.wheelhouse` | Product ops & deploy control plane (Clean-Arch .NET 10 + Vue) | Active | Prototype |
| `wow-two-platform.wheelhouse-canary` | Sample Vue + .NET + PostgreSQL app Wheelhouse deploys to dev and prod to prove every deployment flow | v0.1 built; awaiting first deploy | Prototype |
| `.github` | Org-wide GitHub config | Active | Prototype |

## wow-two-sdk (public libs & tools)

Org: [github.com/wow-two-sdk](https://github.com/wow-two-sdk) — installable packages, tools, clients.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-sdk.language.core` | Time providers, enum extensions, type abstractions | Published | Prototype |
| `wow-two-sdk.language.linq` | LINQ extensions | Published | Prototype |
| `wow-two-sdk.language.serialization` | JSON/object serialization | Published | Prototype |
| `wow-two-sdk.ai.semantic-kernel` | Semantic Kernel integration | Active | Prototype |
| `wow-two-sdk.ai.nlp` | NLP utilities | Active | Prototype |
| `wow-two-sdk.package-analyzer` | Batch repo/package management across orgs | v1.0 | Prototype |
| `wow-two-sdk.resilience-patterns` | Resilience and retry patterns | Active | Prototype |

## wow-two-sdk-beta (beta SDK packages)

Org: [github.com/wow-two-sdk-beta](https://github.com/wow-two-sdk-beta) — beta-forever packages. Mirror of `wow-two-sdk` for unstable / iterating libs. Repos are **public** (Pages requirement on free tier) but Issues/Discussions disabled to keep contributor surface minimal.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-sdk-beta.files` | File Storage and Sharing for every product: store, upload, transform, share and serve its files under one contract. | Active (beta): dev deploys through Wheelhouse since 2026-11-09; the empty `wow-two-platform/wow-two-platform.storage.file` goes to the archive | Prototype |
| `wow-two-sdk-beta.events` | Shared event catalog fed by SCFD and curated in review, with private tracking per organization | In progress: image v0.1.8 runs on events-dev, NuGet 10.0.3-beta, npm 0.0.3; Desk reads it (system/sessions/events-integration) | Prototype |
| `wow-two-sdk-beta.scfd` | Source Collection and Feed Delivery. Scheduled pipelines capture, normalize and deliver records to connected products; its source readers ship in the same repo. | In progress: v0.2, one product with its source readers (system/sessions/events-integration #63) | Prototype |
| `wow-two-sdk-beta.browser` | Engine-independent browser contract and its Chromium adapters: sessions, pages, frames, cookies, stealth and navigation guards for products that read the rendered web. | In progress (beta): v0.1, not published | Prototype |
| `wow-two-sdk-beta.ore` | Outbound Request Execution. Sends HTTP requests and fetches pages under host policy, with typed outcomes over direct, proxy, IP-lease or browser routes. | In progress (beta): v0.1, not published | Prototype |
| `wow-two-sdk-beta.be` | be sdk — `WoW2.Sdk.Beta.Be[.X]` (nuget.org), namespace `WoW.Two.Sdk.Beta.Be[.X]`; mono-lib: hosting, observability, web, mediator, identity, data. Code: `engineering/codebase/wow-two-sdk-beta-be/` | Active (beta) | Prototype |
| `wow-two-sdk-beta.fe` | fe sdk — `@wow-two-beta/fe` (npm), Vue 3 components, application adapters, browser capabilities. Code: `engineering/codebase/wow-two-sdk-beta-fe/`; the parked React `@wow-two-beta/ui` sits in `engineering/codebase/wow-two-front-beta-sdk/` | Active (beta) | Prototype |
| `wow-two-sdk-beta.ios` | ios sdk — `WoW2SdkBetaIos` (SwiftPM, resolved by git tag), modules `WoW2Ios[{Layer}]`: themed SwiftUI components, theme tokens, API client, config, logging. Code: `engineering/codebase/wow-two-sdk-beta-ios/` | Active (beta) | Prototype |
| `wow-two-sdk-beta.product-template` | Copyable product-repo template — the canonical conformant structure `create-repo` stamps out (a template, not a package) | Active | Prototype |
| `wow-two-sdk-beta.domain-template` | Copyable domain-repo template — one SDK domain's NuGet family, npm package, service and image with tag-derived releases; `create-repo` stamps it with `SHAPE=domain` (a template, not a package) | Active | Prototype |
| `wow-two-sdk-beta.identity` | Our own identity: user store, OIDC provider, hosted sign-in and admin console, shipped as an SDK library, a self-hosted image or a provided service. | In progress: first Wheelhouse target `identity-prod` (Haven's instance on ocharo-vps), 2026-11-21 | Prototype |
| `wow-two-sdk-beta.ai` | Provider routing with fallback, versioned prompts, an inference log with prices, and model evals. | Planned | Prototype |

## wow-two-kb (knowledge base)

Org: [github.com/wow-two-kb](https://github.com/wow-two-kb) — code samples, runnable demos, real-world docs.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-kb.welcome` | Welcome page / index | Stub | Prototype |
| `wow-two-kb.dotnet.efcore` | EF Core ORM patterns | Has code | Prototype |
| `wow-two-kb.dotnet.efcore.issues` | EF Core common issues & solutions | Has docs | Prototype |
| `wow-two-kb.dotnet.mediatr` | MediatR examples (Messages, Streams, PipelineBehavior) | Has code | Prototype |
| `wow-two-kb.dotnet.httpclient` | HttpClient REST docs | Has docs | Prototype |
| `wow-two-kb.dotnet.concurrency` | Async/concurrent patterns | Has code | Prototype |
| `wow-two-kb.dotnet.generics` | Generic programming | Has code | Prototype |
| `wow-two-kb.dotnet.di` | IoC/DI container patterns | Has code | Prototype |
| `wow-two-kb.dotnet.security.identity` | Identity & auth | Has code | Prototype |
| `wow-two-kb.dotnet.security.base` | Base security framework | Has code | Prototype |
| `wow-two-kb.dotnet.webapi` | ASP.NET Core Web API helpers | Has code | Prototype |
| `wow-two-kb.dotnet.api.rest` | HTTP/REST communication patterns | Has code | Prototype |
| `wow-two-kb.dotnet.notifications` | Event-based notifications | Has code | Prototype |
| `wow-two-kb.dotnet.notifications.framework` | Notifications framework | Has code | Prototype |
| `wow-two-kb.dotnet.optimization.general` | Performance optimization | Has code | Prototype |
| `wow-two-kb.dotnet.optimization.db` | DB & memory optimization | Has code | Prototype |
| `wow-two-kb.dotnet.mapping` | AutoMapper patterns | Has code | Prototype |
| `wow-two-kb.dotnet.files` | File I/O | Has code | Prototype |
| `wow-two-kb.dotnet.data.abstractions` | Data access abstractions | Has code | Prototype |
| `wow-two-kb.dotnet.jobs` | Background jobs & scheduling | Has code | Prototype |
| `wow-two-kb.dotnet.framework` | .NET framework patterns | Has code | Prototype |

## wow-two-apps (community products)

Org: [github.com/wow-two-apps](https://github.com/wow-two-apps) — no public repos yet.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-apps.med-text-fab` | DS3-150 bandage machine parameter analysis and Vue/.NET educational 3D simulator | Local repository; uncalibrated model; no version track | Prototype |
| `wow-two-apps.home-atlas` | Private home reference mapping and layered Vue/.NET 3D renovation workbench | Local repository; mapping under review; no version track | Prototype |

> **Note**: Apps like Feedback.Analyzer, DDLParser, StudyMate etc. are still in the old `WoW-2-0-Projects` org and haven't been migrated yet.

## wow-two-games (games platform)

Org: [github.com/wow-two-games](https://github.com/wow-two-games) — the browser games platform: the engine, the player-facing client and its services.

| Repo | Purpose | Status | Stage |
|------|---------|--------|-------|
| `wow-two-games.engine` | Browser 3D game engine on three.js WebGPU: `@wow-two-games/engine`, its studio and character tools. Code: `engineering/codebase/wow-two-games-engine/` | v0.1 open; linked, not published | Prototype |
| `wow-two-games.play` | The player-facing client: the Vue web app over the engine today, a room server and game modes later. Code: `engineering/codebase/play.frontend-services/` | v0.1 open; the co-op sniper prototype; links the engine checkout | Prototype |
| `wow-two-games.services` | The platform's backend services: Rooms now, Content next | Rooms service v0.1: rooms by code, signed join tickets; in memory, not deployed | Prototype |

## 10x Ventures

Hub: [sulton-max/10x-ventures](https://github.com/sulton-max/10x-ventures) — The owner's venture portfolio from idea to live, and ventures and client work run for others.

| Repo / local folder | Purpose | Status | Stage |
|---|---|---|---|
| `sulton-max/10x-venture-forever-pin` · `workbench/maxs-projects/ventures/saas/10x-venture-forever-pin` | ForeverPin QR and programmable links | Active, v0.9 | Prototype |
| `sulton-max/10x-ven-haven` · `workbench/maxs-projects/ventures/saas/10x-ven-haven` | Haven: real estate platform for Tashkent; agents classify, triage and publish ListingShelf listings | Active; v1.1 and v1.2 in progress | Prototype |
| `ventures.surface-pattern` · `workbench/maxs-projects/ventures/saas/ventures.surface-pattern` | Surface Pattern: local repeat-pattern studio, surface previews and print exports | v0.1 local studio built; demand and physical print validation pending | Prototype |
| `sulton-max/ventures.listing-shelf` · `workbench/maxs-projects/ventures/saas/ventures.listing-shelf` | ListingShelf: listing/post crawler and archive; OLX and Domtut initial adapters, no social media | v0.2 built (Vue shelf console, SDK 10.0.59); verification pending | Prototype |
| `ventures.pose-coach` · `workbench/maxs-projects/ventures/consumer/ventures.pose-coach` | PoseCoach: iPhone photo director (Swift/SwiftUI) with a .NET API and Vue console | v0.1 duo collage flow built locally (pattern check, alignment, collage, eye screens); iPhone verification pending | Prototype |
| `ventures.retainer-balance` · `workbench/maxs-projects/ventures/saas/ventures.retainer-balance` | Retainer Balance — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.documentation-checker` · `workbench/maxs-projects/ventures/saas/ventures.documentation-checker` | Documentation Checker — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.file-watch` · `workbench/maxs-projects/ventures/saas/ventures.file-watch` | File Watch — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.procedure-review` · `workbench/maxs-projects/ventures/saas/ventures.procedure-review` | Procedure Review — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.training-seats` · `workbench/maxs-projects/ventures/saas/ventures.training-seats` | Training Seats — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.epub-review` · `workbench/maxs-projects/ventures/saas/ventures.epub-review` | Epub Review — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.customer-promises` · `workbench/maxs-projects/ventures/saas/ventures.customer-promises` | Customer Promises — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.vendor-renewals` · `workbench/maxs-projects/ventures/saas/ventures.vendor-renewals` | Vendor Renewals — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.config-checker` · `workbench/maxs-projects/ventures/saas/ventures.config-checker` | Config Checker — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `ventures.podcast-readiness` · `workbench/maxs-projects/ventures/saas/ventures.podcast-readiness` | Podcast Readiness — first-ten SaaS pilot | Local v0.1 implemented and tested; authenticated Vue/.NET pilot; launch gates remain | Prototype |
| `sulton-max/10x-ventures-prism` · `workbench/maxs-projects/ventures/saas/10x-ventures-prism` | PRISM: browser parametric room and interior modeler — 2D plan editor and live 3D | v0.15 shipped; v0.16 parked for the engine rewrite; v0.17 planned | Prototype |
| `sulton-max/10x-ventures-transcript-forge` · `workbench/maxs-projects/ventures/saas/10x-ventures-transcript-forge` | TranscriptForge: YouTube transcription engine (captions first, Whisper fallback) under a creator repurposing suite | v0.8 in progress | Prototype |
| `ventures.hijinx` · `workbench/maxs-projects/ventures/consumer/ventures.hijinx` | Hijinx: web-first party and fun apps (web, PWA and native shells) fed by Fun Vault packs | v0.1 in progress; no remote | Prototype |
| `ventures.fun-vault` · `workbench/maxs-projects/ventures/consumer/ventures.fun-vault` | Fun Vault: curated fun-content library (pranks, party games, icebreakers) that Hijinx and Arcade consume as packs | Usable content library; no remote | Prototype |
| `ventures.arcade` · `workbench/maxs-projects/ventures/consumer/ventures.arcade` | Arcade: Telegram Mini App games collection (Vue on a .NET host), monetized with Telegram Stars cosmetics | v0.1 in progress (15 games in the launcher); no remote | Prototype |
| `ventures.matinee` · `workbench/maxs-projects/ventures/consumer/ventures.matinee` | Matinee: personal movie theater — .NET library server, Vue app, Photino laptop and Capacitor iPhone shells with device sync | v0.1 built 2026-10-20 (server, Vue app, macOS app, iOS simulator); owner review pending; no remote | Prototype |
| `sift` · `workbench/maxs-projects/ventures/saas/sift` | Sift: curated anti-brainrot YouTube feed ranked by information density | v0.2 in progress; no remote | Prototype |
| `ventures.pbn-studio` · `workbench/maxs-projects/ventures/saas/ventures.pbn-studio` | PbnStudio: photo to custom paint-by-numbers kit generator | v0.1 in progress; no remote | Prototype |
| `sulton-max/10x-ventures.museums-gallery` · `workbench/maxs-projects/ventures/consumer/ventures.museums-gallery` | Museums Gallery: desktop-first gallery of Uzbekistan's museums and heritage sites | v0.1 frontend-only; seed data unverified | Prototype |
| `sulton-max/ventures.tnis` · `workbench/maxs-projects/ventures/saas/ventures.tnis` | TNIS: transport network impact simulation, continued as a product after the National Transport Hackathon 2026 | v0.3 in progress | Prototype |
| `ventures.city-vision` · `workbench/maxs-projects/ventures/labs/ventures.city-vision` | City Vision: speculative circular city with six satellites — vision, domains and baseline parameters | Documentation and drawings; no application code; no remote | Prototype |
| `sulton-max/trademark-watcher-poc` · `workbench/maxs-projects/ventures/saas/trademark-watcher-poc` | Trademark Watcher: filing watcher that ranks recent registry filings by similarity to a keyword | POC scaffold; idle since 2026-05 | Prototype |
| `sulton-max/acquisition-explorer-poc` · `workbench/maxs-projects/ventures/saas/acquisition-explorer-poc` | Acquisition Explorer: company and M&A ownership graph | Frontend scaffold; idle since 2026-05 | Prototype |
| `sulton-max/pdf-editor` · `workbench/maxs-projects/ventures/saas/pdf-editor` | PDF Editor: PDF editing tool | Scaffold; scope undefined; idle since 2026-05 | Prototype |
| `sulton-max/10x-fin-nt` · `workbench/maxs-projects/ventures/labs/10x-fin-nt` | NT auction tracker for Uzbekistan | Dormant; kept as a personal tool | Prototype |
| `ventures.unpause` · `workbench/maxs-projects/ventures/consumer/ventures.unpause` | Unpause: kids learn English through films; a phone checkpoint game on missed words resumes the film and an end test unlocks the next | Spec 2026-10-21 (specs/unpause.md); no repository yet; validation sprint before scaffold | Prototype |
| `ventures.frame-coach` · `workbench/maxs-projects/ventures/consumer/ventures.frame-coach` | FrameCoach: iPhone composition coach for phone photography; a Reels-style recipe feed opens the camera with a guide overlay, and results post back for votes | Spec 2026-11-10 (wow-two-ws ideas/composition-coach-spec.md); no repository yet; competitor app trials before scaffold | Prototype |
| `10x-venture-forever-pin-promo` · `workbench/maxs-projects/ventures/saas/10x-venture-forever-pin-promo` | ForeverPin promo and hero videos (Remotion) | Usable; local only | Prototype |
| `airfryer-3d` · `workbench/maxs-projects/ventures/labs/airfryer-3d` | Scroll-driven 3D product ad page (procedural Three.js model, GSAP choreography) | Usable concept page; local only | Prototype |
| `sulton-max/ventures.tnis-mintrans` · `workbench/maxs-projects/clients/mintrans/ventures.tnis-mintrans` | TNIS Mintrans: the ministry handoff cut of TNIS, implemented by the ministry's own team | Handoff cut for Mintrans UZ: technical document, reference implementation and data request | Prototype |
| `National-transport-hackathon/track-2-transportbrain` · `workbench/maxs-projects/clients/mintrans/track-2-transportbrain` | Transport Brain Studio: Track 2 hackathon submission; the jury demo lives in sulton-max/tbs.demo | National Transport Hackathon 2026 submission; organisers own its IP | Prototype |

## ocharo-hq (brand workspace)

Org: [github.com/ocharo-hq](https://github.com/ocharo-hq) — Ocharo's brand organization: platform, studio, marketing and assets, independent of WoW2.

See the [Ocharo repository map](../workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/docs/repositories.md) for active repositories and the adopted Blog, Brand and Catalogue sources.

- `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/` owns Ocharo setup and repository navigation.
- Its Git history and GitHub organization remain independent of WoW2.
- Its managed repositories sit directly under its own ignored `workbench/`.
- Coding chats use the WoW2 root for existing shared hooks and engineering conventions.

| Repo / local folder | Purpose | Status | Stage |
|---|---|---|---|
| `ocharo-platform` · `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-platform` | Ocharo: Desk (platform), Studio, Marketing and the motion lab (assets) under one brand and one domain | One product of four repositories since 2026-10-21 (Wheelhouse decision 70); Desk, Brand, Catalogue, Studio, Marketing and Blog run on dev | Prototype |
| `ocharo-hq` · `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-hq` | Main brand overview and public portfolio README | Published, private; public visibility recommended | Prototype |
| `.github` · `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/.github` | GitHub organization profile at profile/README.md | Public; organization profile published | Prototype |
| `ocharo-trends` · `workbench/mfts-projects/ventures/ocharo-hq/ocharo-ws/workbench/ocharo-trends` | Short-form video trend collection and classification for Ocharo | Local-only | Prototype |
