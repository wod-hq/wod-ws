"""Workspace git flags: `commit` (everything local) and `push` (everything that reaches GitHub).

One store per workspace, `<workspace>/.claude/git-flags.json`, beside this engine: workspace defaults, overrides per
GitHub organization (the lowercase owner in a repository's `origin`, `org:<owner>`) and overrides per repository, keyed
by the path inside the workspace (`workbench/org/repo`), an exclusion that wins over its organization. The effective
flag is the repository's override, else its organization's override, else the default, kind by kind. A repository
without a GitHub `origin` has no organization. Folder overrides (`<folder>/*`) are retired: a legacy key in a store is
never read when resolving. A hash-chained change log sits beside the store; a store that disagrees with its log reads
as every flag OFF until a `_off` directive resets it. A repository's flags live in the innermost workspace store
containing it.

Only exact whole-message user directives change a flag: `~commit_on|off|status <target>`,
`~push_on|off|status <target>`, `~git_on|off <kind>[,<kind>...] <target>...`, `~git_status <target>...` and
`~git_clear <target>...`, where a target is a repository, `org:<owner>` or `*` for the workspace default (`~git_clear`
also takes `repos`, every repository override). Each flag is the final state for every chat; this workflow guard
grants no native execution permission.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_VERSION = 4
# Version 3 held no organizations; it reads as version 4 with none until the next directive writes.
LEGACY_VERSION = 3
# Event fingerprints kept for replay protection; older ones fall off.
SEEN_LIMIT = 100
# `commit` covers ordinary commits and local rewrites of unpushed commits; `push` covers ordinary pushes and gh writes.
KINDS = ('commit', 'push')
# Kinds merged on 2026-09-29; a directive naming one changes nothing and says where it went.
RETIRED = {'history': 'commit', 'gh': 'push'}
DEFAULT = '*'
# `org:<owner>` names a GitHub organization: every repository whose `origin` owner it is, present and future.
ORG = 'org:'
OWNER = re.compile(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}')
# `~git_clear repos` removes every repository override and every legacy folder key.
CLEAR_REPOS = 'repos'
# A target or key ending in `/*` was a folder override; retired on 2026-12-10 and never read.
FOLDER = '/*'
RETIRED_FOLDER = ('folder targets (`<folder>/*`) are retired; name `org:<owner>` for every repository of a GitHub '
                  'organization, or the repository itself')
STORE = Path('.claude') / 'git-flags.json'
LOG = Path('.claude') / 'git-flags.log'
LOCK = Path('.claude') / 'git-flags.lock'
DIRECTIVE = re.compile(r'~(commit|push)_(on|off|status)')
GIT_DIRECTIVE = re.compile(r'~git_(on|off|status|clear)')
MEANING = {
    'commit': 'Ordinary commits and local rewrites of unpushed commits (amend, rebase, cherry-pick, revert, merge, '
              'am, subtree, reset to a commit)',
    'push': 'Ordinary pushes and GitHub writes through gh (pull requests, issues, releases, workflows, secrets, '
            'repository settings)',
}
FLAG_KEYS = {'schema_version', 'workspace', 'revision', 'defaults', 'organizations', 'repositories', 'seen_consents',
             'log_head'}
LEGACY_KEYS = FLAG_KEYS - {'organizations'}
# The GitHub forms of an `origin` URL; the host must be exactly github.com, never a name that merely ends in it.
ORIGIN_URLS = (
    re.compile(r'(?:[^@/\s]+@)?github\.com:/?(?P<owner>[^/\s]+)/(?P<name>[^/\s]+?)(?:\.git)?/?', re.I),
    re.compile(r'(?:https?|ssh|git)://(?:[^@/\s]+@)?github\.com(?::\d+)?/(?P<owner>[^/\s]+)/(?P<name>[^/\s]+?)'
               r'(?:\.git)?/?', re.I),
)
ORIGIN_SECTION = re.compile(r'\[\s*(?i:remote)(?:\s+"origin"|\.(?i:origin))\s*\]')


def repository(path):
    path = Path(path).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('repository must be inside this workspace')
    result = subprocess.run(
        ['git', '-C', str(path), 'rev-parse', '--show-toplevel', '--absolute-git-dir'],
        text=True, capture_output=True, timeout=5, check=True)
    lines = result.stdout.strip().splitlines()
    if len(lines) != 2:
        raise ValueError('cannot resolve repository identity')
    root, git_dir = (Path(line).resolve() for line in lines)
    if not root.is_relative_to(ROOT) or not git_dir.is_relative_to(ROOT):
        raise ValueError('repository and Git directory must be inside this workspace')
    return str(root), str(git_dir)


def repo_root(path):
    return repository(path)[0]


def store_root(root):
    """The innermost workspace at or above `root` that holds a flag store, else this workspace."""
    for directory in (Path(root), *Path(root).parents):
        if (directory / STORE).exists() or (directory / STORE).is_symlink():
            return directory
        if directory == ROOT:
            break
    return ROOT


def key(store, root):
    """A repository's key in its store: its path inside the workspace, `.` for the workspace repository."""
    return os.path.relpath(root, store)


def git_config(root):
    """The config file of the repository checked out at `root`, or None.

    Follows a `.git` file's `gitdir:` (a submodule or nested checkout) and a linked worktree's `commondir`; every path
    must stay inside this workspace. Reading the file runs no subprocess, so no environment variable redirects it."""
    root = Path(root)
    marker = root / '.git'
    try:
        if marker.is_symlink():
            return None
        if marker.is_file():
            text = marker.read_text(encoding='utf-8').strip()
            if not text.startswith('gitdir:'):
                return None
            gitdir = (root / text.split(':', 1)[1].strip()).resolve()
        else:
            gitdir = marker.resolve()
        gitdir.relative_to(ROOT)
        common = gitdir / 'commondir'
        if common.is_file():
            gitdir = (gitdir / common.read_text(encoding='utf-8').strip()).resolve()
            gitdir.relative_to(ROOT)
        config = (gitdir / 'config').resolve()
        config.relative_to(ROOT)
        return config if config.is_file() else None
    except (OSError, ValueError):
        return None


def config_origin(config):
    """The first `url` of the `[remote "origin"]` section of a git config file, or None."""
    try:
        text = Path(config).read_text(encoding='utf-8', errors='replace')
    except OSError:
        return None
    inside = False
    for line in text.splitlines():
        line = line.strip()
        header = re.match(r'\[[^\]]*\]', line)
        if header:
            inside = bool(ORIGIN_SECTION.fullmatch(header.group()))
            line = line[header.end():].strip()
        if inside:
            match = re.match(r'url\s*=\s*(\S+)', line, re.I)
            if match:
                return match.group(1).strip('"')
    return None


def url_owner(url):
    """The lowercase GitHub owner of an `origin` URL (`https://github.com/o/r`, `git@github.com:o/r`,
    `ssh://git@github.com/o/r`), or None for any other host or shape."""
    for pattern in ORIGIN_URLS:
        match = pattern.fullmatch(url or '')
        if match and OWNER.fullmatch(match.group('owner')):
            return match.group('owner').lower()
    return None


def origin_owner(root):
    """The lowercase GitHub organization of the repository checked out at `root`, from its `origin`, or None."""
    config = git_config(root)
    return url_owner(config_origin(config)) if config else None


def org_owner(target):
    """The lowercase owner an `org:<owner>` target names, None for any other target; a bad name raises ValueError."""
    if target[:len(ORG)].lower() != ORG:
        return None
    owner = target[len(ORG):]
    if not OWNER.fullmatch(owner):
        raise ValueError(f'`{target}` is not `org:<owner>` with a GitHub organization name')
    return owner.lower()


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def consent_id(session_id, turn_id, text):
    return hashlib.sha256(json.dumps([session_id, turn_id, text]).encode()).hexdigest()


def empty(store, revision=0, head=None):
    return {'schema_version': SCHEMA_VERSION, 'workspace': str(store), 'revision': revision,
            'defaults': {kind: False for kind in KINDS}, 'organizations': {}, 'repositories': {},
            'seen_consents': [], 'log_head': head}


def body(state):
    """The store content its log entry vouches for: everything but the pointer to that entry."""
    return {name: value for name, value in state.items() if name != 'log_head'}


def upgraded(state):
    """The version 4 form of a version 3 store, in memory only; anything else comes back unchanged."""
    if (isinstance(state, dict) and set(state) == LEGACY_KEYS and type(state['schema_version']) is int
            and state['schema_version'] == LEGACY_VERSION):
        return {**state, 'schema_version': SCHEMA_VERSION, 'organizations': {}}
    return state


def valid_flags(flags, complete=False):
    return (isinstance(flags, dict) and all(name in KINDS and type(value) is bool for name, value in flags.items())
            and (set(flags) == set(KINDS) if complete else bool(flags)))


def valid_store(state, store):
    """A store of this workspace with boolean flags; who set them and why stay in the log as evidence."""
    if not isinstance(state, dict) or set(state) != FLAG_KEYS:
        return False
    repositories, organizations, seen = state['repositories'], state['organizations'], state['seen_consents']
    return (type(state['schema_version']) is int and state['schema_version'] == SCHEMA_VERSION
            and state['workspace'] == str(store)
            and type(state['revision']) is int and state['revision'] >= 1
            and valid_flags(state['defaults'], complete=True)
            and isinstance(organizations, dict)
            and all(isinstance(name, str) and OWNER.fullmatch(name) and name == name.lower() and valid_flags(flags)
                    for name, flags in organizations.items())
            and isinstance(repositories, dict)
            and all(nonempty(name) and not os.path.isabs(name) and name != DEFAULT and valid_flags(flags)
                    for name, flags in repositories.items())
            and isinstance(seen, list) and all(isinstance(item, str) for item in seen)
            and isinstance(state['log_head'], str))


def log_lines(store):
    """The non-blank lines of the change log, without their newlines; missing means none."""
    path = store / LOG
    if path.is_symlink():
        raise ValueError('the change log is a symbolic link')
    try:
        return [line for line in path.read_bytes().split(b'\n') if line.strip()]
    except FileNotFoundError:
        return []


def prefix(lines):
    """The hash a repair entry commits to: every log line before it."""
    return hashlib.sha256(b''.join(line + b'\n' for line in lines)).hexdigest()


def verified_head(lines):
    """The last entry once the chain verifies from its last repair anchor, None for an empty log.

    Each entry carries the hash of the one before; a repair entry instead commits to every line before it, so the
    broken history stays as evidence while the chain restarts. Raises ValueError on any break."""
    entries = [json.loads(line) for line in lines]
    if not all(isinstance(entry, dict) for entry in entries):
        raise ValueError('a line is not an object')
    if not entries:
        return None
    start = max((index for index, entry in enumerate(entries) if entry.get('repair') is True), default=0)
    for index in range(start, len(entries)):
        entry = entries[index]
        if entry.get('hash') != digest({name: value for name, value in entry.items() if name != 'hash'}):
            raise ValueError('entry {} fails its hash'.format(index + 1))
        if index > start:
            expected = entries[index - 1]['hash']
        else:
            expected = prefix(lines[:index]) if entry.get('repair') is True else None
        if entry.get('prev') != expected:
            raise ValueError('entry {} breaks the chain'.format(index + 1))
    return entries[-1]


def load(store):
    """(state, problem): the verified store, or None with the reason it cannot be trusted (every flag reads OFF).

    A version 3 store loads as version 4 with no organizations; the log still vouches for the bytes as stored."""
    path = store / STORE
    try:
        head = verified_head(log_lines(store))
    except (OSError, ValueError) as exc:
        return None, 'its change log is broken: {}'.format(exc)
    if path.is_symlink():
        return None, 'the store is a symbolic link'
    try:
        stored = json.loads(path.read_text())
    except FileNotFoundError:
        # No store yet, or a deleted one: every flag OFF, and the next change continues the log.
        return empty(store, head['revision'] if head else 0, head['hash'] if head else None), None
    except (OSError, ValueError):
        return None, 'the store is not readable JSON'
    state = upgraded(stored)
    if not valid_store(state, store):
        return None, 'the store fails its schema'
    if head is None or head['hash'] != state['log_head'] or head.get('state') != digest(body(stored)) \
            or head.get('revision') != state['revision']:
        return None, 'the store does not match its change log; it was edited outside a directive'
    return state, None


def fresh(store):
    """An all-OFF state and the repair anchor for a store that cannot be trusted."""
    lines = log_lines(store)
    revision = 0
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if isinstance(entry, dict) and type(entry.get('revision')) is int:
            revision = max(revision, entry['revision'])
    return empty(store, revision), prefix(lines)


@contextmanager
def locked(store):
    fd = os.open(store / LOCK, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def record(store, state, changes, evidence, anchor=None):
    """Appends the change to the log, then replaces the store atomically; the caller holds the lock."""
    path = store / STORE
    if path.is_symlink():
        raise ValueError('the flag store must not be a symbolic link')
    state['revision'] += 1
    entry = {'revision': state['revision'], 'at': datetime.now(timezone.utc).isoformat(), 'changes': changes,
             **evidence, 'state': digest(body(state)), 'prev': anchor if anchor is not None else state['log_head']}
    if anchor is not None:
        entry['repair'] = True
    entry['hash'] = digest(entry)
    fd = os.open(store / LOG, os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a+b') as stream:
        size, separate = stream.seek(0, os.SEEK_END), False
        if size:  # a hand edit may drop the last newline; the entry must still start its own line
            stream.seek(size - 1)
            separate = stream.read(1) != b'\n'
        stream.write((b'\n' if separate else b'') + canonical(entry).encode() + b'\n')
        stream.flush()
        os.fsync(stream.fileno())
    state['log_head'] = entry['hash']
    fd, name = tempfile.mkstemp(prefix='.git-flags-', dir=store / '.claude')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(state, stream, indent=2, sort_keys=True)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def effective(state, name, kind, owner=None):
    """(value, source) of one flag: the repository's override (an exclusion), else its organization's override, else
    the workspace default. `owner` is the lowercase owner of the repository's GitHub `origin`, None when it has none.
    Legacy `<folder>/*` keys are never read."""
    override = state['repositories'].get(name, {}) if name is not None and not name.endswith(FOLDER) else {}
    if kind in override:
        return override[kind], 'override'
    held = state['organizations'].get(owner, {}) if owner else {}
    if kind in held:
        return held[kind], 'org ' + owner
    return state['defaults'][kind], 'default'


def label(root):
    return os.path.relpath(root, ROOT) if Path(root).is_relative_to(ROOT) else str(root)


def describe(kind, root, value, source):
    """One flag of one repository as the user and the agent read it."""
    name = label(root)
    if not value:
        if kind == 'push':
            return f'PUSH PERMISSION: OFF for {root} ({source}). The developer pushes and writes to GitHub.'
        return (f'COMMIT PERMISSION: OFF for {root} ({source}). Staging remains permitted; '
                'the developer commits and rewrites history.')
    if kind == 'push':
        return (f'PUSH PERMISSION: ON for {root} ({source}). Ordinary pushes and gh writes are permitted in every '
                f'chat until `~push_off {name}`. Report each pushed branch and range and each GitHub write. '
                'Force, delete and mirror pushes remain forbidden.')
    return (f'COMMIT PERMISSION: ON for {root} ({source}). Ordinary commits and local rewrites of unpushed commits '
            f'are permitted in every chat until `~commit_off {name}`. Inspect staged paths and report each commit '
            'and rewrite. Pushes follow the push flag.')


def describe_default(kind, store, value):
    state = 'ON' if value else 'OFF'
    return (f'{kind.upper()} PERMISSION: {state} by default in {store}: every repository without its own override, '
            f'present and future. {MEANING[kind]}.')


def describe_organization(kind, owner, value, source):
    """One flag of every repository whose origin owner is `owner` and that has no override of its own."""
    state = 'ON' if value else 'OFF'
    return (f'{kind.upper()} PERMISSION: {state} for organization {owner} ({source}): every repository whose origin '
            f'owner is {owner} without its own override, present and future. {MEANING[kind]}.')


def describe_unmatched(kind, owner, value):
    """One flag for a GitHub write on `owner/name` that no checked-out repository matches."""
    if value:
        return (f'{kind.upper()} PERMISSION: ON for organization {owner} (org {owner}), which holds the flag for '
                f'a repository that is not checked out. Report each GitHub write.')
    return (f'{kind.upper()} PERMISSION: OFF for organization {owner}: it has no `{kind}` override that is ON, and '
            f'the default never applies to a repository that is not checked out. The developer turns it on with '
            f'`~git_on {kind} org:{owner}`.')


def describe_invalid(kind, root, store, problem):
    return (f'{kind.upper()} PERMISSION: OFF for {root}; invalid state: {problem} ({store / STORE}). '
            f'Every flag in that store reads OFF until a `~git_off` directive resets it.')


def flags_line(state, name, owner=None):
    return ' · '.join('{} {} ({})'.format(kind, 'ON' if value else 'OFF', source)
                      for kind in KINDS for value, source in [effective(state, name, kind, owner)])


def summary(root):
    """Every effective flag of one repository on one line."""
    store = store_root(root)
    state, problem = load(store)
    if problem:
        return f'GIT FLAGS for {root}: every flag OFF; the store {store / STORE} is invalid: {problem}.'
    return f'GIT FLAGS for {root}: {flags_line(state, key(store, root), origin_owner(root))}.'


def org_summary(store, owner):
    """Every effective flag of a repository of an organization without its own override, then the overrides that win."""
    state, problem = load(store)
    where = '' if store == ROOT else f' in {store}'
    if problem:
        return f'GIT FLAGS for {ORG}{owner}{where}: every flag OFF; the store {store / STORE} is invalid: {problem}.'
    line = (f'GIT FLAGS for {ORG}{owner}{where} (each repository whose origin owner is {owner}, without its own '
            f'override): {flags_line(state, None, owner)}.')
    inside = [f'{name} (' + ' · '.join('{} {}'.format(kind, 'ON' if value else 'OFF')
                                       for kind, value in sorted(flags.items())) + ')'
              for name, flags in sorted(state['repositories'].items())
              if not name.endswith(FOLDER) and origin_owner(store / name) == owner]
    return line + (' Own overrides under it: ' + ', '.join(inside) + '.' if inside else '')


def org_status(store, owner, kind):
    """One flag of an organization target."""
    state, problem = load(store)
    if problem:
        return describe_invalid(kind, f'organization {owner}', store, problem)
    return describe_organization(kind, owner, *effective(state, None, kind, owner))


def overview(store):
    """The workspace defaults, every organization override and every repository override, one line each."""
    state, problem = load(store)
    if problem:
        return f'GIT FLAGS in {store}: every flag OFF; the store is invalid: {problem}.'

    def kinds(flags):
        return ' · '.join('{} {}'.format(kind, 'ON' if value else 'OFF') for kind, value in sorted(flags.items()))
    lines = [f'GIT FLAGS in {store} (revision {state["revision"]}):',
             '- * default: ' + kinds({kind: state['defaults'][kind] for kind in KINDS}) + ' (default)']
    for owner in sorted(state['organizations']):
        lines.append(f'- {ORG}{owner}: ' + kinds(state['organizations'][owner]) + f' (org {owner})')
    for name in sorted(state['repositories']):
        lines.append(f'- {name}: ' + kinds(state['repositories'][name])
                     + (' (legacy folder, ignored)' if name.endswith(FOLDER) else ' (override)'))
    return '\n'.join(lines)


def status(repo, session_id=None, kind='commit'):
    """One flag of the repository holding `repo`; `session_id` is accepted for older callers and unused."""
    root, _ = repository(repo)
    store = store_root(root)
    state, problem = load(store)
    if problem:
        return describe_invalid(kind, root, store, problem)
    return describe(kind, root, *effective(state, key(store, root), kind, origin_owner(root)))


def statuses(repo, session_id=None):
    if repo.endswith(FOLDER):
        raise ValueError(RETIRED_FOLDER)
    owner = org_owner(repo)
    if owner is not None:
        return '\n'.join([*(org_status(ROOT, owner, kind) for kind in KINDS), org_summary(ROOT, owner)])
    root, _ = repository(repo)
    return '\n'.join([*(status(root, None, kind) for kind in KINDS), summary(root)])


def session_status(cwd):
    """The working repository's effective flags for session start; empty outside this workspace's repositories."""
    try:
        return summary(repository(cwd)[0])
    except (ValueError, OSError, subprocess.SubprocessError):
        return ''


def enabled(kind, path):
    """(allowed, reason) for one flag of the repository holding `path`; any doubt reads as OFF."""
    try:
        root, _ = repository(path)
        store = store_root(root)
        state, problem = load(store)
        if problem:
            return False, describe_invalid(kind, root, store, problem)
        value, source = effective(state, key(store, root), kind, origin_owner(root))
        return value, describe(kind, root, value, source)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        return False, f'{kind.upper()} PERMISSION: OFF; the repository cannot be resolved: {exc}'


def organization(kind, owner, path=None):
    """(allowed, reason) for a GitHub write on a repository that is not checked out, from its organization alone.

    Only the organization's own override of `kind` counts, never the default. `path` names the checkout folder a new
    repository will land in, when the layout names one: its store decides, else this workspace's. Any doubt reads
    as OFF."""
    try:
        owner = (owner or '').lower()
        if not OWNER.fullmatch(owner):
            raise ValueError(f'`{owner}` is not a GitHub organization name')
        store = store_root(path) if path is not None else ROOT
        state, problem = load(store)
        if problem:
            return False, describe_invalid(kind, f'organization {owner}', store, problem)
        value = state['organizations'].get(owner, {}).get(kind, False)
        return value, describe_unmatched(kind, owner, value)
    except (ValueError, OSError) as exc:
        return False, f'{kind.upper()} PERMISSION: OFF; {exc}.'


def creation(kind, owner, path=None):
    """(allowed, reason) for creating a repository in organization `owner`, read from the organization's override.

    `path` is where the layout will clone it, when it names one: it must sit inside this workspace and be missing or
    an empty directory. The path never decides the flag. Any doubt reads as OFF."""
    try:
        if path is not None:
            path = Path(path)
            path = (path if path.is_absolute() else ROOT / path).resolve()
            if path == ROOT or not path.is_relative_to(ROOT):
                raise ValueError(f'{path} is not a checkout path inside this workspace')
            if path.exists() and (not path.is_dir() or any(path.iterdir())):
                raise ValueError(f'{path} already exists, so the new repository has no free checkout path')
        return organization(kind, owner, path)
    except (ValueError, OSError) as exc:
        return False, f'{kind.upper()} PERMISSION: OFF; {exc}.'


def directive_text(text):
    """Decode only the supported Markdown escapes in a leading permission marker."""
    if not isinstance(text, str):
        return text
    text = text.strip()
    for kind in (*KINDS, 'git'):
        for action in ('on', 'off', 'status', 'clear'):
            escaped = '\\~' + kind + '\\_' + action
            if text.startswith(escaped) and text[len(escaped):len(escaped) + 1].isspace():
                return '~' + kind + '_' + action + text[len(escaped):]
    return text


def arguments(text, pattern):
    """The shell words of a whole-message directive, or None."""
    text = directive_text(text)
    if not isinstance(text, str) or '\n' in text.strip() or '\r' in text.strip():
        return None
    if not re.match(pattern.pattern + r'\s', text.strip()):
        return None
    try:
        return shlex.split(text.strip())
    except ValueError:
        return None


def directive(text):
    """(action, target, kind) for a whole-message `~commit_*` / `~push_*` directive; None otherwise.

    The entire user message must be one directive; examples and quoted transcripts are data."""
    args = arguments(text, DIRECTIVE)
    match = DIRECTIVE.fullmatch(args[0]) if args and len(args) == 2 else None
    if not match:
        return None
    return match.group(2), args[1], match.group(1)


def git_directive(text):
    """(action, kinds, targets) for a whole-message `~git_on|off|status|clear` directive; None otherwise.

    `~git_on <kind>[,<kind>...] <target>...` and `~git_off <kind>[,...]|all <target>...` name each kind once;
    `~git_status <target>...` reads every kind; `~git_clear <target>...` removes the override at each target, both
    kinds. A retired kind yields the action `retired`, which changes nothing."""
    args = arguments(text, GIT_DIRECTIVE)
    match = GIT_DIRECTIVE.fullmatch(args[0]) if args else None
    if not match:
        return None
    action = match.group(1)
    if action in ('status', 'clear'):
        kinds, targets = KINDS, args[1:]
    elif len(args) < 3:
        return None
    else:
        names = args[1].split(',')
        if len(set(names)) != len(names):
            return None
        if action == 'off' and names == ['all']:
            kinds = KINDS
        elif all(name in KINDS for name in names):
            kinds = tuple(names)
        elif all(name in KINDS or name in RETIRED for name in names):
            action, kinds = 'retired', tuple(names)
        else:
            return None  # `all` never enables; an unknown kind voids the directive
        targets = args[2:]
    if not targets or len(set(targets)) != len(targets):
        return None
    return action, tuple(kinds), tuple(targets)


def directives(text):
    """Every (action, target, kind) a whole-message directive names; None otherwise."""
    single = directive(text)
    if single is not None:
        return [single]
    parsed = git_directive(text)
    if parsed is None:
        return None
    action, kinds, targets = parsed
    return [(action, target, kind) for target in targets for kind in kinds]


def resolve(target, action=None):
    """(store, key, repository root) for a directive target: `*` is this workspace's default, `org:<owner>` an
    organization and, for `~git_clear` alone, `repos` every repository override; the root is None for each of them.

    A repository target must name the repository's root: a folder inside one (`workbench/org` inside the hub) would
    otherwise set the enclosing repository's flag, so it voids the directive. A `<folder>/*` target is retired."""
    if target == DEFAULT:
        if action == 'clear':
            raise ValueError('`*` is the default, not an override; `~git_off all *` turns it off')
        return ROOT, DEFAULT, None
    owner = org_owner(target)
    if owner is not None:
        return ROOT, ORG + owner, None
    if action == 'clear' and target == CLEAR_REPOS:
        return ROOT, CLEAR_REPOS, None
    if target.endswith(FOLDER):
        raise ValueError(RETIRED_FOLDER)
    path = (ROOT / target).resolve()
    root, _ = repository(path)
    if Path(root) != path:
        raise ValueError(f'{target} is a folder inside {root}, not a repository root; name the repository root, or '
                         '`org:<owner>` for every repository of a GitHub organization')
    store = store_root(root)
    name = key(store, root)
    if name[:len(ORG)].lower() == ORG:
        raise ValueError(f'{target} cannot be told from an `org:<owner>` target; rename the folder')
    return store, name, root


def clear_override(state, name, kind):
    """Removes `kind` from the override at `name` -- `org:<owner>`, a repository key, or `repos` for every repository
    key, legacy folder keys included -- and an override left empty with it. Returns the changes made."""
    if name.startswith(ORG):
        bucket, keys, tag = state['organizations'], [name[len(ORG):]], ORG
    else:
        bucket, tag = state['repositories'], ''
        keys = list(bucket) if name == CLEAR_REPOS else [name]
    changes = []
    for held in keys:
        flags = bucket.get(held)
        if flags and kind in flags:
            del flags[kind]
            changes.append({'target': tag + held, 'kind': kind, 'value': None})
            if not flags:
                del bucket[held]
    return changes


def cleared(state, store, name, root, changes):
    """What one `~git_clear` target removed, and the flags it falls through to."""
    if name == CLEAR_REPOS:
        removed = sorted({change['target'] for change in changes})
        return (f'Cleared {len(removed)} repository override(s) in {store}: ' + ', '.join(removed)
                + '. Organization overrides and defaults stay.' if removed
                else f'No repository override in {store}; nothing to clear.')
    if name.startswith(ORG):
        owner = name[len(ORG):]
        return (f'Cleared the override of organization {owner}; each of its repositories without its own override '
                f'now reads: {flags_line(state, None, owner)}.' if changes
                else f'No override of organization {owner}; nothing to clear.')
    return (f'Cleared the override of {root}; it now reads: '
            f'{flags_line(state, name, origin_owner(root))}.' if changes
            else f'No override of {root}; nothing to clear.')


def change(payload, sid, parsed, targets):
    """Records the changes of one genuine user prompt event, one log entry per store, and describes the result."""
    if not nonempty(sid) or not nonempty(payload.get('turn_id')):
        return 'Git flags unchanged: native user event identity is missing; no grant recorded.'
    groups = {}
    for action, target, kind in parsed:
        store, name, root = targets[target]
        groups.setdefault(store, {})[(action, name, kind)] = root
    event = consent_id(sid, payload['turn_id'], payload['prompt'])
    lines = []
    for store, items in groups.items():
        with locked(store):
            state, problem = load(store)
            anchor = None
            if problem:
                if any(action != 'off' for action, _, _ in items):
                    lines.append(f'Git flags unchanged in {store}: {problem}. Every flag there reads OFF; '
                                 'a `~git_off` directive resets the store, then enable again.')
                    continue
                state, anchor = fresh(store)
                lines.append(f'The flag store in {store} was invalid ({problem}); it restarts with every flag OFF.')
            if event in state['seen_consents']:
                lines.append(f'This directive was already recorded in {store}; state unchanged.')
                continue
            changes, removed = [], {}
            for action, name, kind in items:
                if action == 'clear':
                    removed.setdefault(name, []).extend(clear_override(state, name, kind))
                    continue
                if name == DEFAULT:
                    flags = state['defaults']
                elif name.startswith(ORG):
                    flags = state['organizations'].setdefault(name[len(ORG):], {})
                else:
                    flags = state['repositories'].setdefault(name, {})
                flags[kind] = action == 'on'
                changes.append({'target': name, 'kind': kind, 'value': action == 'on'})
            changes += [made for each in removed.values() for made in each]
            roots = {name: root for (_, name, _), root in items.items()}
            if not changes:
                lines += [cleared(state, store, name, roots[name], made) for name, made in removed.items()]
                continue
            state['seen_consents'] = [*state['seen_consents'], event][-SEEN_LIMIT:]
            record(store, state, changes, {'session_id': sid, 'turn_id': payload['turn_id'],
                                           'prompt': payload['prompt'], 'base': str(ROOT)}, anchor)
            for (action, name, kind), root in items.items():
                if action == 'clear':
                    continue
                if name == DEFAULT:
                    lines.append(describe_default(kind, store, state['defaults'][kind]))
                elif name.startswith(ORG):
                    lines.append(describe_organization(kind, name[len(ORG):],
                                                       *effective(state, None, kind, name[len(ORG):])))
                else:
                    lines.append(describe(kind, root, *effective(state, name, kind, origin_owner(root))))
            lines += [cleared(state, store, name, roots[name], made) for name, made in removed.items()]
    return '\n'.join(lines)


def report(parsed, targets, single):
    """Status of each target: one flag for `~commit_status` / `~push_status`, every flag for `~git_status`."""
    lines = []
    for target in dict.fromkeys(target for _, target, _ in parsed):
        store, name, root = targets[target]
        if single:
            kind = parsed[0][2]
            if name.startswith(ORG):
                lines.append(org_status(store, name[len(ORG):], kind))
                continue
            if name != DEFAULT:
                lines.append(status(root, None, kind))
                continue
            state, problem = load(store)
            lines.append(f'{kind.upper()} PERMISSION: OFF by default in {store}; invalid state: {problem}.'
                         if problem else describe_default(kind, store, state['defaults'][kind]))
        else:
            lines.append(overview(store) if name == DEFAULT
                         else org_summary(store, name[len(ORG):]) if name.startswith(ORG) else summary(root))
    return '\n'.join(lines)


def prompt(payload):
    sid = payload.get('session_id')
    text = payload.get('prompt')
    parsed = directives(text)
    try:
        if parsed and payload.get('hook_event_name') == 'UserPromptSubmit':
            retired = [kind for action, _, kind in parsed if action == 'retired' and kind in RETIRED]
            if retired:
                return ('Git flags unchanged: ' + ', '.join(
                    f'`{kind}` merged into `{RETIRED[kind]}`' for kind in dict.fromkeys(retired))
                    + '. The kinds are `commit` and `push`; repeat the directive with those.')
            # Every named target resolves before any flag changes, so a bad path changes nothing.
            targets = {target: resolve(target, parsed[0][0]) for target in dict.fromkeys(t for _, t, _ in parsed)}
            if parsed[0][0] == 'status':
                return report(parsed, targets, directive(text) is not None)
            return change(payload, sid, parsed, targets)
        return session_status(payload.get('cwd') or ROOT)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        return 'Git flags unchanged; no grant recorded: ' + str(exc)


def close(payload):
    """Replies, Stop events and child lifecycles do not change repository flags."""


def words(command):
    if not isinstance(command, str) or any(char in command for char in ('$', '`', '\n', '\r')):
        return []
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ''
    try:
        return list(lexer)
    except ValueError:
        return []


def git_command(command, cwd):
    args = words(command)
    if not args or args.pop(0) != 'git':
        return None
    if len(args) >= 2 and args[0] == '-C':
        cwd = str(Path(cwd) / args[1])
        args = args[2:]
    return cwd, args


# Push options that only add history; anything else (force, delete, mirror, prune, no-verify) stays the developer's.
PUSH_OPTIONS = {'-u', '--set-upstream', '--tags', '--follow-tags'}
SHELL_PUNCTUATION = set('();<>|&')


def ordinary_commit(args):
    return len(args) == 3 and args[:2] == ['commit', '-m'] and bool(args[2].strip())


def ordinary_push(args):
    """`push [-u] [<remote> [<refspec>...]]` alone: a forced (`+ref`) or deleting (`:ref`) refspec is not ordinary."""
    if not args or args[0] != 'push':
        return False
    for arg in args[1:]:
        if not arg or set(arg) <= SHELL_PUNCTUATION:
            return False  # a compound or redirected command is never the ordinary form
        if arg.startswith('-'):
            if arg not in PUSH_OPTIONS:
                return False
        elif arg.startswith(('+', ':')):
            return False
    return True


def configured_remote(cwd, args):
    """True when a push names no remote, or one the repository has configured; a URL or a path never is one."""
    named = [arg for arg in args[1:] if not arg.startswith('-')]
    if not named:
        return True
    try:
        result = subprocess.run(['git', '-C', str(cwd), 'remote'], text=True, capture_output=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and named[0] in result.stdout.split()


def assess(payload, command, cwd):
    """(allowed, reason) for an ordinary commit or push, each decided by its repository flag; None otherwise.

    An ordinary push names no remote or a remote configured in the repository; a URL or a path is a remote write in
    disguise, so that push is not the ordinary form."""
    parsed = git_command(command, cwd)
    if parsed is None:
        return None
    cwd, args = parsed
    kind = ('commit' if ordinary_commit(args)
            else 'push' if ordinary_push(args) and configured_remote(cwd, args) else None)
    if kind is None:
        return None
    if not nonempty(payload.get('turn_id')):
        return False, f'{kind.capitalize()} blocked: missing native turn identity. Repository flag unchanged.'
    allowed, reason = enabled(kind, cwd)
    return bool(allowed), reason


def permits(payload, command, cwd):
    result = assess(payload, command, cwd)
    return result is not None and result[0]


def notice(payload, command, cwd):
    """Kept for callers: with each flag as the final state there is no per-chat confirmation to surface."""
    return ''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['status'])
    parser.add_argument('--repo', default='.', help='a repository, `org:<owner>`, or `*` for the whole store')
    args = parser.parse_args()
    try:
        print(overview(ROOT) if args.repo == DEFAULT else statuses(args.repo))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, 'Cannot inspect repository flags: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
