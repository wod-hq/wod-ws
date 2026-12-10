#!/bin/zsh
# D2 of the WoD rename (system/sessions/wod-rename/context.md): points each local origin at its renamed GitHub repo.
# Generated 2026-12-10 by otto; every new URL checked with `gh api repos/{owner}/{repo}` before writing. Run from anywhere.
set -u
WS=/Users/max/Projects/10x-ws/workbench/career/engineering/wow-two/wow-two-ws
ok=0; bad=0
repoint() { git -C "$WS/$1" remote set-url origin "$2" && [[ "$(git -C "$WS/$1" remote get-url origin)" == "$2" ]] && ok=$((ok+1)) || { echo "FAILED $1"; bad=$((bad+1)); }; }
repoint . https://github.com/wod-hq/wod-ws.git
repoint workbench/wow-two-apps/wow-two-apps.meme-world https://github.com/wod-apps/wod-apps.meme-world.git
repoint workbench/wow-two-games/wow-two-games.engine https://github.com/wod-games/wod-games.engine.git
repoint workbench/wow-two-games/wow-two-games.play https://github.com/wod-games/wod-games.play.git
repoint workbench/wow-two-games/wow-two-games.services https://github.com/wod-games/wod-games.services.git
repoint workbench/wow-two-kb/wow-two-kb.backend-dotnet https://github.com/wod-kb/wod-kb.backend-dotnet.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.api.rest https://github.com/wod-kb/wod-kb.dotnet.api.rest.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.concurrency https://github.com/wod-kb/wod-kb.dotnet.concurrency.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.data.abstractions https://github.com/wod-kb/wod-kb.dotnet.data.abstractions.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.di https://github.com/wod-kb/wod-kb.dotnet.di.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.efcore https://github.com/wod-kb/wod-kb.dotnet.efcore.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.efcore.issues https://github.com/wod-kb/wod-kb.dotnet.efcore.issues.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.files https://github.com/wod-kb/wod-kb.dotnet.files.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.framework https://github.com/wod-kb/wod-kb.dotnet.framework.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.generics https://github.com/wod-kb/wod-kb.dotnet.generics.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.httpclient https://github.com/wod-kb/wod-kb.dotnet.httpclient.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.jobs https://github.com/wod-kb/wod-kb.dotnet.jobs.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.mapping https://github.com/wod-kb/wod-kb.dotnet.mapping.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.mediatr https://github.com/wod-kb/wod-kb.dotnet.mediatr.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.notifications https://github.com/wod-kb/wod-kb.dotnet.notifications.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.notifications.framework https://github.com/wod-kb/wod-kb.dotnet.notifications.framework.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.optimization.db https://github.com/wod-kb/wod-kb.dotnet.optimization.db.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.optimization.general https://github.com/wod-kb/wod-kb.dotnet.optimization.general.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.security.base https://github.com/wod-kb/wod-kb.dotnet.security.base.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.security.identity https://github.com/wod-kb/wod-kb.dotnet.security.identity.git
repoint workbench/wow-two-kb/wow-two-kb.dotnet.webapi https://github.com/wod-kb/wod-kb.dotnet.webapi.git
repoint workbench/wow-two-kb/wow-two-kb.welcome https://github.com/wod-kb/wod-kb.welcome.git
repoint workbench/wow-two-meta/wow-two-meta.career-strategies https://github.com/wod-meta/wod-meta.career-strategies.git
repoint workbench/wow-two-meta/wow-two-meta.legacy.core https://github.com/wod-meta/wod-meta.legacy.core.git
repoint workbench/wow-two-meta/wow-two-meta.legacy.old-core https://github.com/wod-meta/wod-meta.legacy.old-core.git
repoint workbench/wow-two-platform/.github https://github.com/wod-platform/.github.git
repoint workbench/wow-two-platform/wow-two-platform.comms.infra https://github.com/wod-platform/wod-platform.comms.infra.git
repoint workbench/wow-two-platform/wow-two-platform.contrimap https://github.com/wod-platform/wod-platform.contrimap.git
repoint workbench/wow-two-platform/wow-two-platform.core.app https://github.com/wod-platform/wod-platform.core.app.git
repoint workbench/wow-two-platform/wow-two-platform.core.di https://github.com/wod-platform/wod-platform.core.di.git
repoint workbench/wow-two-platform/wow-two-platform.core.exceptions https://github.com/wod-platform/wod-platform.core.exceptions.git
repoint workbench/wow-two-platform/wow-two-platform.core.validations https://github.com/wod-platform/wod-platform.core.validations.git
repoint workbench/wow-two-platform/wow-two-platform.data.relational https://github.com/wod-platform/wod-platform.data.relational.git
repoint workbench/wow-two-platform/wow-two-platform.data.transport https://github.com/wod-platform/wod-platform.data.transport.git
repoint workbench/wow-two-platform/wow-two-platform.design-patterns https://github.com/wod-platform/wod-platform.design-patterns.git
repoint workbench/wow-two-platform/wow-two-platform.docs.api https://github.com/wod-platform/wod-platform.docs.api.git
repoint workbench/wow-two-platform/wow-two-platform.main https://github.com/wod-platform/wod-platform.main.git
repoint workbench/wow-two-platform/wow-two-platform.pipelines https://github.com/wod-platform/wod-platform.pipelines.git
repoint workbench/wow-two-platform/wow-two-platform.secrets-vault https://github.com/wod-platform/wod-platform.secrets-vault.git
repoint workbench/wow-two-platform/wow-two-platform.storage.cache https://github.com/wod-platform/wod-platform.storage.cache.git
repoint workbench/wow-two-platform/wow-two-platform.storage.file https://github.com/wod-platform/wod-platform.storage.file.git
repoint workbench/wow-two-platform/wow-two-platform.templates.ai https://github.com/wod-platform/wod-platform.templates.ai.git
repoint workbench/wow-two-platform/wow-two-platform.wheelhouse https://github.com/wod-platform/wod-platform.wheelhouse.git
repoint workbench/wow-two-platform/wow-two-platform.wheelhouse-canary https://github.com/wod-platform/wod-platform.wheelhouse-canary.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.ai https://github.com/wod-sdk-beta/wod-sdk-beta.ai.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.be https://github.com/wod-sdk-beta/wod-sdk-beta.be.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.browser https://github.com/wod-sdk-beta/wod-sdk-beta.browser.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.events https://github.com/wod-sdk-beta/wod-sdk-beta.events.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.fe https://github.com/wod-sdk-beta/wod-sdk-beta.fe.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.files https://github.com/wod-sdk-beta/wod-sdk-beta.files.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.harvest-adapters https://github.com/wod-sdk-beta/wod-sdk-beta.harvest-adapters.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.identity https://github.com/wod-sdk-beta/wod-sdk-beta.identity.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.ios https://github.com/wod-sdk-beta/wod-sdk-beta.ios.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.ore https://github.com/wod-sdk-beta/wod-sdk-beta.ore.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.product-template https://github.com/wod-sdk-beta/wod-sdk-beta.product-template.git
repoint workbench/wow-two-sdk-beta/wow-two-sdk-beta.scfd https://github.com/wod-sdk-beta/wod-sdk-beta.scfd.git
repoint workbench/wow-two-sdk/wow-two-sdk.ai.nlp https://github.com/wod-sdk/wod-sdk.ai.nlp.git
repoint workbench/wow-two-sdk/wow-two-sdk.ai.semantic-kernel https://github.com/wod-sdk/wod-sdk.ai.semantic-kernel.git
repoint workbench/wow-two-sdk/wow-two-sdk.language.core https://github.com/wod-sdk/wod-sdk.language.core.git
repoint workbench/wow-two-sdk/wow-two-sdk.language.linq https://github.com/wod-sdk/wod-sdk.language.linq.git
repoint workbench/wow-two-sdk/wow-two-sdk.language.serialization https://github.com/wod-sdk/wod-sdk.language.serialization.git
repoint workbench/wow-two-sdk/wow-two-sdk.package-analyzer https://github.com/wod-sdk/wod-sdk.package-analyzer.git
repoint workbench/wow-two-sdk/wow-two-sdk.resilience-patterns https://github.com/wod-sdk/wod-sdk.resilience-patterns.git
repoint workbench/wow-two/.github https://github.com/wod-hq/.github.git
repoint workbench/wow-two/wow-two.refinement https://github.com/wod-hq/wod-hq.refinement.git
repoint workbench/wow-two/wow-two.roadmap https://github.com/wod-hq/wod-hq.roadmap.git
repoint workbench/wow-two/wow-two.standards https://github.com/wod-hq/wod-hq.standards.git
echo "repointed: $ok, failed: $bad"
