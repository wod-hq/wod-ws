# product-stage -- the rule text per stage

*Last updated: 2026-12-14*

> Read by `.claude/hooks/product-stage.py`; the script holds no rule prose.
> One `## {Stage}` section per stage in `catalog.yml` (`unset` when an entry has no `stage`), each holding exactly one line -- the text the script prints after the stage.
> A missing file, a section without exactly one line or a stage with no section makes the script print one warning line instead.

## Prototype
confirmed-first: only what the developer named changes; nothing else is edited -- what the rest needs, and every break the scope causes, is a layer task in the active version doc, worked layer by layer down from the scope; checks, agent briefs and commits cover the scope only, and the solution builds when the walk ends

## Internal
every module is reviewed: a break moves our own consumers in the same pass; data is still disposable

## Pilot
external users rely on it: data is kept, and a break ships with a migration and a cut-over

## Stable
users rely on it: contracts are versioned, and a removal is deprecated first

## unset
no stage recorded: ask the developer before any breaking change
