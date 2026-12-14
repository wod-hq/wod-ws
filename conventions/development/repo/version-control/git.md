# Git

*Last updated: 2026-11-20*

> Commit-message format **and** the agent⇄human commit protocol, for every repo under `wod-ws/`.
> Purpose — a uniform, scannable history whose subject reads as *what changed* (past tense); and one unambiguous rule for who publishes (the repository push flag decides).

## Shared defaults

Message format, type vocabulary, cohesive scope and index operations: [personal Git conventions](/Users/max/.claude/conventions/git.md).

---

## Large files

A binary in git is permanent. Every later version of it stays in the pack forever, and every clone pays for all of them. The decision is made **before the first commit that introduces it**, because after the first push the only fix is a history rewrite.

Route a file over **1 MB** by asking one question — *can it be regenerated?*

| The file | Route |
|---|---|
| Regenerable from a script in the repo (a bake, a build, a dump) | gitignore it; the script is the source of truth |
| Regenerable, but the product promises a clone that runs with no bake and no network | **LFS** |
| Not regenerable — a supplied export, a licensed asset, a captured fixture | **LFS** |
| Text that diffs and compresses — `.sql`, `.csv`, `.jsonl`, `.json` | plain git, whatever the size |
| Under 1 MB | plain git — LFS is not worth its client dependency at that size |

- must verify `git-lfs` and the repository's effective LFS filters through read-only checks before staging LFS files
- must leave `git lfs install` and required filter/hook configuration to the human; configuration writes follow [Discipline](#discipline)
- may run `git lfs track` and stage `.gitattributes` within the authorized scope once the required filters exist; track before staging the binary
- must commit `.gitattributes` in the same commit as the first tracked binary
- must track by extension, not by path — `*.pmtiles`, not `public/tiles/*.pmtiles`; a moved file silently leaves LFS otherwise
- must state the LFS requirement in the repo `README.md` — a clone without `git-lfs` checks out **pointer text**, and the failure is silent until something reads the file
- must check the current [GitHub LFS billing and allowances](https://docs.github.com/en/billing/concepts/product-billing/git-lfs) before committing to storage or download usage
- should keep a large artefact out of git entirely when a release asset or an object store will do — LFS is the answer when the file must be *in the tree*, not merely *available*

Repairing a binary already in pushed history:

- must treat it as a rewrite, never a `.gitattributes` add — the blobs are in the pack and adding a pattern changes nothing
- must run it **before parallel lanes open** — a rewrite mid-flight strands every other chat's local branch
- must expect every SHA from the first affected commit onward to change, and must re-point the commits cited in the repo's own docs
- must measure first — `git lfs migrate info --everything --above=1MB` names the patterns and their weight
- the rewrite itself is `git lfs migrate import --everything --include="…"` followed by a force-push, and it is the **developer's** to run (see *Discipline*)
- must run **`git lfs checkout`** after the migrate — it leaves every tracked file in the working copy as a 133-byte pointer, and nothing warns you; the app 404s its own assets until the smudge runs
- must not trust a backup ref through a rewrite — `--everything` rewrites `backup/*` too, and a following `gc --prune=now` deletes the originals; clone the repo elsewhere first if a rollback is wanted
- must re-point every commit SHA the repo's own docs cite — map old to new by commit subject, `git log --oneline --grep`

---

## Discipline

- **must** run a flagged command only while the target repository's flag of its kind is `ON`: `commit` (the ordinary commit plus local rewrites — amend, `merge`, `rebase`, `cherry-pick`, `revert`, `am`, `subtree`, soft/mixed `reset`) and `push` (the ordinary push plus every `gh` write). A rewrite never replaces a commit already on a remote-tracking branch. Only commands that are risky and used often get a flag. Enforced by the `guard-git` PreToolUse hook ([../../../../.claude/hooks/guard-git.py](../../../../.claude/hooks/guard-git.py)).
- flags live in the workspace store `.claude/git-flags.json`: `~git_on <kind> *` sets the workspace default for every repository, a per-repository directive an override; `~git_status *` lists both.
- **must** follow the [shared repository git flags](/Users/max/.claude/conventions/git.md#repository-commit-permission) and their [local adapter](../../../../.claude/commit-permission.md); the kinds and their commands are listed there.
- **must not** ever run a risky command that is rarely needed: forcing, deleting or mirror pushes, `reset --hard`, worktree `restore`, `checkout -- <path>`, `clean`, `config` and `remote` writes, ref surgery, `gh repo delete`; no flag unlocks them.
- **may** run `git add`, unforced `git mv` / `git rm`, `git apply`, `git pull`, `git stash`, branch create / switch, `git fetch`, and every read-only git.
- **must** request the exact `~git_on <kind> <repo>` directive when a task needs a gated command whose flag is `OFF`; never infer a flag from prose.
- **lane check** — `commit`, `pull` and `stash push` stop once, naming the files, when the tree carries modified / staged paths this session never wrote. That is probably a parallel chat's in-flight work. A `pull --ff-only` with no autostash, passed or configured, skips it: it never overwrites or commits a modified file (2026-10-30). Ask the developer *is another lane working right now?*; if none is, the dirt is completed-but-uncommitted work and the retry goes through. The hook knows "this session wrote it" from the ledger `.claude/hooks/track-touch.py` keeps.
- may stage and unstage explicit task paths; prefer `git restore --staged -- <paths>`. Index-only path resets and cached patches/removals are permitted.
- must follow the authorized task scope and handover cadence; an agreed batch iteration does not require repeated staging approval.
- must prepare the scoped staged set and message; execute only while the repository commit flag is `ON`.
- may push in the ordinary form only while the repository push flag is `ON`; otherwise hand push requests to the developer.
- parallel-lane rules (assume-intentional · no-revert · stage only your own files): [../../../agentic-workflow/agentic-workflow.md](../../../agentic-workflow/agentic-workflow.md).

---

## Scripts

- must parse `git status --porcelain` lines unstripped: the first two columns are the status, and stripping the
  output drops the first line's leading space, so a fixed `line[3:]` cuts its path.
- must cut the status field with a pattern (`^\s*\S{1,2}\s+`) when the output arrives stripped.

---

## Protocol (agent ⇄ human)

Per commit, in this order:

1. within the authorized task scope, agent **carves the index** using explicit paths. Stage and unstage task-owned paths as needed; preserve unrelated staged work.
2. agent prints the **staged path list** + the commit message (`{type}: {past-tense} {what}`).
3. agent commits and reports the SHA only while the repository commit flag is `ON`; otherwise the developer commits. Pushing follows the separate push flag.
4. an agreed batch iteration authorizes subsequent batches; preserve any requested human commit-by-commit handover.

- **carve** = shape the index so the staged set is exactly one lane's cohesive change, nothing else.
- read the result with `git status --short` — staged column commits, unstaged column stays behind.
- may `git add -A` / `-u` / `.` only when the entire resolved file set is within the authorized scope; inspect the index for unrelated work.
- must print the staged paths, not only the message — a shared index makes the message alone unprovable.
- must re-check `git status` right before printing — a concurrent lane can stage between add and report.
- must preserve another lane's prepared commit unless the user authorizes changing that staged set.
- found foreign paths staged → report them; don't quietly unstage.
- must keep each commit buildable where practical; flag a split that can't be (e.g. rename-only) before staging --
  a `Prototype` scope commits red, unflagged →
  [confirmed first](../../../agentic-workflow/agentic-workflow.md#confirmed-first) § *Commits*.
