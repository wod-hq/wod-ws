"""Exercise the workspace git flag store in throwaway workspaces; never run a commit.

Set COMMIT_PERMISSION_MODULE to the candidate module being reviewed. Every test uses a new temporary workspace and
repositories, so the production store is untouched.
"""
import contextlib
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


WORKSPACE_ROOT = Path(os.environ.get('COMMIT_PERMISSION_WORKSPACE', Path(__file__).resolve().parents[3]))
DEFAULT_MODULE = WORKSPACE_ROOT / '.claude/hooks/commit_permission.py'
MODULE_PATH = Path(os.environ.get('COMMIT_PERMISSION_MODULE', DEFAULT_MODULE))
spec = importlib.util.spec_from_file_location('repository_commit_permission_under_test', MODULE_PATH)
consent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(consent)


class FlagStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='commit-permission-tests-')
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name).resolve()
        (self.workspace / '.claude').mkdir()
        self.repo_a = self.workspace / 'repository-a'
        self.repo_b = self.workspace / 'repository-b'
        for repo in (self.repo_a, self.repo_b):
            subprocess.run(['git', 'init', '--quiet', str(repo)], check=True, capture_output=True, text=True)
            subprocess.run(['git', '-C', str(repo), 'remote', 'add', 'origin', 'https://example.invalid/x.git'],
                           check=True, capture_output=True, text=True)
            (repo / 'nested').mkdir()
        root_patch = patch.object(consent, 'ROOT', self.workspace)
        root_patch.start()
        self.addCleanup(root_patch.stop)
        self.store = self.workspace / '.claude/git-flags.json'
        self.log = self.workspace / '.claude/git-flags.log'
        self.payload = {'hook_event_name': 'UserPromptSubmit', 'session_id': 'chat-a',
                        'turn_id': 'turn-1', 'cwd': str(self.repo_a)}
        self.next_user_turn = 1
        self.command = 'git commit -m "fix: corrected repository commit permission"'

    def directive(self, text, payload=None):
        if payload is None:
            payload = dict(self.payload, turn_id='turn-' + str(self.next_user_turn))
            self.next_user_turn += 1
        return consent.prompt(dict(payload, prompt=text))

    def enable(self, repo=None, payload=None):
        return self.directive('~commit_on ' + str(repo or self.repo_a), payload)

    def disable(self, repo=None, payload=None):
        return self.directive('~commit_off ' + str(repo or self.repo_a), payload)

    def enable_push(self, repo=None, payload=None):
        return self.directive('~push_on ' + str(repo or self.repo_a), payload)

    def disable_push(self, repo=None, payload=None):
        return self.directive('~push_off ' + str(repo or self.repo_a), payload)

    def permits(self, command=None, payload=None, cwd=None):
        return consent.permits(payload or self.payload, command or self.command, str(cwd or self.repo_a))

    def on(self, kind, repo=None):
        return consent.enabled(kind, str(repo or self.repo_a))[0]

    def state_bytes(self):
        return self.store.read_bytes() if self.store.exists() else None

    def state(self):
        return json.loads(self.store.read_text())

    def entries(self):
        return [json.loads(line) for line in self.log.read_text().splitlines() if line.strip()]

    def tamper(self, **changes):
        state = self.state()
        for field, value in changes.items():
            state[field] = value
        self.store.write_text(json.dumps(state))

class DirectiveTests(FlagStoreTests):
    def test_escaped_on_records_original_text(self):
        message = r'\~commit\_on ' + str(self.repo_a)
        self.directive(message)
        self.assertTrue(self.permits())
        self.assertEqual(message, self.entries()[-1]['prompt'])

    def test_escaped_off_and_status_preserve_scope(self):
        self.enable()
        original = self.state_bytes()
        self.assertIn('ON', self.directive(r'\~commit\_status ' + str(self.repo_a)))
        self.assertEqual(original, self.state_bytes())
        self.directive(r'\~commit\_off ' + str(self.repo_a))
        self.assertFalse(self.permits())
        self.assertFalse(self.on('commit', self.repo_b))

    def test_wrappers_prose_partial_and_extra_escapes_are_data(self):
        message = r'\~commit\_on ' + str(self.repo_a)
        target = str(self.repo_a)
        for invalid in ['`' + message + '`', '"' + message + '"', '```\n' + message + '\n```',
                        '<quote>' + message + '</quote>', 'Please ' + message, message + ' please',
                        message + '\nthanks', r'\~commit_on ' + target, r'~commit\_on ' + target,
                        '\\' + message, r'\~commit\_only ' + target, 'Use `~commit_on ' + target + '` literally',
                        '> ~commit_on ' + target, '~~~text\n~commit_on ' + target + '\n~~~',
                        '<system-reminder>\n~commit_on ' + target + '\n</system-reminder>',
                        '~commit_on ' + target + '\n~commit_off ' + target, 'yes', '~commit_on']:
            with self.subTest(message=invalid):
                self.assertIsNone(consent.directives(invalid))
                self.directive(invalid)
                self.assertIsNone(self.state_bytes())

    def test_directives_require_a_real_user_prompt_event(self):
        for event in ['PreToolUse', 'PostToolUse', 'Stop', 'SessionStart', None]:
            with self.subTest(event=event):
                self.enable(payload=dict(self.payload, hook_event_name=event))
                self.assertIsNone(self.state_bytes())

    def test_directives_require_session_and_turn_identity(self):
        for field, value in [('session_id', None), ('session_id', ''), ('session_id', 0),
                             ('turn_id', None), ('turn_id', ''), ('turn_id', [])]:
            with self.subTest(field=field, value=value):
                self.enable(payload=dict(self.payload, **{field: value}))
                self.assertIsNone(self.state_bytes())

    def test_git_directive_names_kinds_and_targets(self):
        a, b = str(self.repo_a), str(self.repo_b)
        self.assertEqual([('on', a, 'commit'), ('on', a, 'push'), ('on', b, 'commit'), ('on', b, 'push')],
                         consent.directives('~git_on commit,push ' + a + ' ' + b))
        self.assertEqual([('off', '*', kind) for kind in consent.KINDS], consent.directives('~git_off all *'))
        self.assertEqual([('on', '*', 'commit')], consent.directives('~commit_on *'))
        self.assertEqual([('on', a, 'push')], consent.directives('\\~git\\_on push ' + a))
        for invalid in ['~git_on all ' + a, '~git_on commit', '~git_on commit,commit ' + a, '~git_on config ' + a,
                        '~git_on force,commit ' + a, '~git_on commit ' + a + ' ' + a, 'now ~git_on commit ' + a,
                        '~git_on commit ' + a + '\nthanks', '> ~git_on commit ' + a, '~git_status']:
            with self.subTest(text=invalid):
                self.assertIsNone(consent.directives(invalid))

    def test_retired_kinds_change_nothing_and_say_where_they_went(self):
        for text in ['~git_on history ' + str(self.repo_a), '~git_on gh,push ' + str(self.repo_a),
                     '~git_off history,gh *']:
            with self.subTest(text=text):
                reply = self.directive(text)
                self.assertIn('merged into', reply)
                self.assertIsNone(self.state_bytes())

    def test_a_folder_that_is_not_a_repository_root_voids_the_directive(self):
        subprocess.run(['git', 'init', '--quiet', str(self.workspace)], check=True, capture_output=True)
        (self.workspace / 'workbench/group').mkdir(parents=True)
        for text in ['~git_on push workbench/group', '~push_on workbench/group', '~git_on push workbench',
                     '~git_on push ' + str(self.repo_a / 'nested'), '~git_on push ' + str(self.repo_a) + ' workbench/group',
                     '~git_on push * workbench/group', '~git_off push workbench/group']:
            with self.subTest(text=text):
                self.assertIn('not a repository root', self.directive(text))
                self.assertIsNone(self.state_bytes())
        self.directive('~git_on push .')
        self.directive('~git_on commit org:wod-hq')
        self.directive('~git_on commit ' + str(self.repo_a))
        self.assertEqual({'.': {'push': True}, 'repository-a': {'commit': True}}, self.state()['repositories'])
        self.assertEqual({'wod-hq': {'commit': True}}, self.state()['organizations'])

    def test_one_bad_target_changes_nothing(self):
        self.directive('~git_on commit ' + str(self.repo_a) + ' ' + str(self.workspace / 'missing-repo'))
        self.assertIsNone(self.state_bytes())
        self.directive('~git_on commit * ' + str(self.workspace / 'missing-repo'))
        self.assertIsNone(self.state_bytes())


class StoreTests(FlagStoreTests):
    def test_off_is_default_without_creating_a_store(self):
        self.assertFalse(self.permits())
        self.assertIn('OFF', consent.status(str(self.repo_a)))
        self.assertIsNone(self.state_bytes())

    def test_on_is_recorded_in_the_workspace_store_with_evidence(self):
        self.enable()
        self.assertTrue(self.permits())
        state = self.state()
        self.assertEqual({'commit': True}, state['repositories']['repository-a'])
        self.assertEqual({'commit': False, 'push': False}, state['defaults'])
        self.assertEqual(4, state['schema_version'])
        self.assertEqual({}, state['organizations'])
        self.assertEqual(str(self.workspace), state['workspace'])
        entry = self.entries()[-1]
        self.assertEqual(state['log_head'], entry['hash'])
        self.assertEqual(('chat-a', 'turn-1', '~commit_on ' + str(self.repo_a)),
                         (entry['session_id'], entry['turn_id'], entry['prompt']))
        self.assertEqual([{'target': 'repository-a', 'kind': 'commit', 'value': True}], entry['changes'])
        self.assertEqual(0o600, self.store.stat().st_mode & 0o777)
        self.assertEqual([], list(self.repo_a.joinpath('.git').glob('codex-*')))

    def test_flag_applies_to_every_chat_until_off(self):
        self.enable()
        new_chat = dict(self.payload, session_id='chat-b', turn_id='new-turn')
        self.assertTrue(self.permits(payload=new_chat))
        self.assertNotIn('confirm', consent.status(str(self.repo_a)).lower())
        self.disable(payload=new_chat)
        self.assertFalse(self.permits())

    def test_repeated_on_from_another_chat_records_it(self):
        self.enable()
        revision = self.state()['revision']
        self.enable(payload=dict(self.payload, session_id='chat-b', turn_id='new-turn'))
        self.assertEqual(revision + 1, self.state()['revision'])
        self.assertEqual('chat-b', self.entries()[-1]['session_id'])
        self.assertTrue(self.permits())

    def test_repository_flags_are_independent(self):
        self.enable(self.repo_a)
        self.assertFalse(self.permits(cwd=self.repo_b))
        self.enable(self.repo_b)
        self.disable(self.repo_a)
        self.assertFalse(self.permits(cwd=self.repo_a))
        self.assertTrue(self.permits(cwd=self.repo_b))

    def test_subdirectories_and_symlinks_resolve_the_same_repository(self):
        self.enable()
        self.assertTrue(self.permits(cwd=self.repo_a / 'nested'))
        link = self.workspace / 'repository-alias'
        link.symlink_to(self.repo_a, target_is_directory=True)
        self.assertTrue(self.permits(cwd=link))

    def test_explicit_git_c_resolves_the_actual_repository(self):
        self.enable()
        self.assertTrue(self.permits('git -C ' + shlex.quote(str(self.repo_a)) + ' commit -m "fix: x"',
                                     cwd=self.workspace))
        self.assertTrue(self.permits('git -C repository-a commit -m "fix: x"', cwd=self.workspace))
        self.assertFalse(self.permits('git -C ' + shlex.quote(str(self.repo_b)) + ' commit -m "fix: x"',
                                      cwd=self.workspace))

    def test_status_directives_never_write(self):
        self.enable()
        original = self.state_bytes()
        for text in ['~commit_status ' + str(self.repo_a), '~push_status ' + str(self.repo_a),
                     '~git_status ' + str(self.repo_a), '~git_status *', '~commit_status *']:
            with self.subTest(text=text):
                self.directive(text)
                self.assertEqual(original, self.state_bytes())

    def test_non_user_events_and_stop_never_change_a_flag(self):
        self.enable()
        original = self.state_bytes()
        for event in ['PreToolUse', 'PostToolUse', 'Stop', 'SessionStart', None]:
            with self.subTest(event=event):
                self.disable(payload=dict(self.payload, hook_event_name=event))
                consent.close(dict(self.payload, hook_event_name=event))
                self.assertEqual(original, self.state_bytes())
        self.assertTrue(self.permits())

    def test_commit_needs_a_native_turn_not_a_chat_identity(self):
        self.enable()
        for sid in [None, '', 0]:
            with self.subTest(session=sid):
                self.assertTrue(self.permits(payload=dict(self.payload, session_id=sid)))
        for turn in [None, '']:
            with self.subTest(turn=turn):
                self.assertFalse(self.permits(payload=dict(self.payload, turn_id=turn)))

    def test_replayed_events_never_undo_newer_changes(self):
        older, newer = dict(self.payload, turn_id='turn-old'), dict(self.payload, turn_id='turn-new')
        self.enable(payload=older)
        self.disable(payload=newer)
        revoked = self.state_bytes()
        self.assertIn('already recorded', self.enable(payload=older))
        self.assertFalse(self.permits())
        self.assertEqual(revoked, self.state_bytes())

    def test_concurrent_events_keep_every_revision_and_the_chain(self):
        self.enable()
        initial = self.state()['revision']

        def change(number):
            payload = dict(self.payload, session_id='chat-' + str(number), turn_id='turn-' + str(number))
            return self.enable(payload=payload) if number % 2 else self.disable(payload=payload)
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(change, range(8)))
        self.assertEqual(initial + 8, self.state()['revision'])
        self.assertIsNone(consent.load(self.workspace)[1])

    def test_status_lists_every_flag_of_a_repository_on_one_line(self):
        self.directive('~git_on push ' + str(self.repo_a))
        status = self.directive('~git_status ' + str(self.repo_a))
        self.assertIn('commit OFF (default)', status)
        self.assertIn('push ON (override)', status)

    def test_session_status_names_the_working_repository(self):
        self.enable()
        self.assertIn('commit ON (override)', consent.session_status(str(self.repo_a / 'nested')))
        self.assertEqual('', consent.session_status('/'))


class DefaultTests(FlagStoreTests):
    def test_star_sets_the_default_for_every_repository_present_and_future(self):
        self.assertIn('ON by default', self.directive('~git_on commit *'))
        later = self.workspace / 'repository-later'
        subprocess.run(['git', 'init', '--quiet', str(later)], check=True)
        for repo in (self.repo_a, self.repo_b, later, self.workspace / 'repository-a/nested'):
            with self.subTest(repo=repo):
                self.assertTrue(self.on('commit', repo))
                self.assertFalse(self.on('push', repo))

    def test_an_off_override_opts_one_repository_out_of_an_on_default(self):
        self.directive('~git_on commit,push *')
        self.directive('~git_off push ' + str(self.repo_b))
        self.assertTrue(self.on('push', self.repo_a))
        self.assertFalse(self.on('push', self.repo_b))
        self.assertTrue(self.on('commit', self.repo_b))

    def test_clearing_the_default_keeps_explicit_overrides(self):
        self.enable(self.repo_a)
        self.directive('~commit_on *')
        self.directive('~commit_off *')
        self.assertTrue(self.on('commit', self.repo_a))
        self.assertFalse(self.on('commit', self.repo_b))

    def test_git_off_all_star_clears_every_default(self):
        self.directive('~git_on commit,push *')
        self.directive('~git_off all *')
        self.assertEqual({'commit': False, 'push': False}, self.state()['defaults'])

    def test_overview_lists_defaults_and_every_override(self):
        self.directive('~git_on commit *')
        self.directive('~git_on push ' + str(self.repo_a))
        self.directive('~git_off commit ' + str(self.repo_b))
        overview = self.directive('~git_status *')
        self.assertIn('* default: commit ON · push OFF', overview)
        self.assertIn('repository-a: push ON', overview)
        self.assertIn('repository-b: commit OFF', overview)


class KindTests(FlagStoreTests):
    def test_ordinary_push_follows_the_push_flag_alone(self):
        pushes = ['git push', 'git push origin main', 'git push -u origin feature/x',
                  'git push --set-upstream origin main', 'git push --follow-tags origin main',
                  'git -C {} push origin main'.format(self.repo_a)]
        self.enable()
        for command in pushes:
            with self.subTest(command=command):
                verdict = consent.assess(self.payload, command, str(self.repo_a))
                self.assertEqual(False, verdict[0])
                self.assertIn('PUSH PERMISSION: OFF', verdict[1])
        self.enable_push()
        for command in pushes:
            with self.subTest(command=command):
                self.assertTrue(self.permits(command=command))
        self.disable_push()
        self.assertFalse(self.permits(command='git push origin main'))
        self.assertTrue(self.permits())

    def test_push_flag_never_permits_a_commit(self):
        self.enable_push()
        self.assertFalse(self.permits())
        self.assertTrue(self.permits(command='git push origin main'))

    def test_git_on_records_each_kind(self):
        self.directive('~git_on commit,push ' + str(self.repo_a))
        self.assertTrue(self.on('commit', self.repo_a / 'nested'))
        self.assertTrue(self.on('push', self.repo_a))
        self.assertFalse(self.on('commit', self.repo_b))

    def test_git_off_all_clears_both_flags(self):
        self.directive('~git_on commit,push ' + str(self.repo_a))
        self.directive('~git_off all ' + str(self.repo_a))
        self.assertFalse(self.on('commit'))
        self.assertFalse(self.on('push'))

    def test_assessment_distinguishes_denial_from_other_commands(self):
        verdict = consent.assess(self.payload, self.command, str(self.repo_a))
        self.assertEqual(False, verdict[0])
        self.assertIsNone(consent.assess(self.payload, 'git status --short', str(self.repo_a)))
        self.assertIsNone(consent.assess(self.payload, 'git push --force', str(self.repo_a)))
        self.enable()
        self.assertEqual(True, consent.assess(self.payload, self.command, str(self.repo_a))[0])

    def test_nonordinary_git_and_shell_commands_remain_blocked(self):
        self.directive('~git_on commit,push ' + str(self.repo_a))
        for command in [
            'git push --force', 'git push -f origin main', 'git push --force-with-lease',
            'git push origin +main', 'git push origin :main', 'git push --delete origin main',
            'git push --mirror', 'git push --no-verify', 'git push && echo done', 'git push | cat',
            'git push origin main; git status', 'git push >/tmp/no',
            'git commit --amend -m test', 'git commit -am test',
            'git commit --no-verify -m test', 'git commit -m test -- file',
            'git -c core.hooksPath=/tmp commit -m test', 'GIT_INDEX_FILE=/tmp/index git commit -m test',
            'git commit -m test; git push', 'git commit -m test && git push',
            'git commit -m "$(touch /tmp/no)"', 'git commit -m "`touch /tmp/no`"',
            'git commit -m test\ngit push', 'git commit-tree HEAD', 'git commit -m test>/tmp/no',
            'git commit -m test&', 'env git commit -m test', '/usr/bin/git commit -m test',
            'git commit -m ""', 'git commit -m "   "', 'git commit -m "unterminated',
            'git commit -m test | cat', 'git commit -m test || true',
        ]:
            with self.subTest(command=command):
                self.assertFalse(self.permits(command=command))

    def test_an_ordinary_push_names_a_configured_remote_never_a_url_or_a_path(self):
        self.enable_push()
        for command in ['git push https://github.com/owner/elsewhere.git main',
                        'git push git@github.com:owner/elsewhere.git main', 'git push ../repository-b main',
                        'git push ' + str(self.repo_b) + ' main', 'git push file:///tmp/elsewhere.git main',
                        'git push -u https://example.invalid/x.git main', 'git push upstream main']:
            with self.subTest(command=command):
                self.assertIsNone(consent.assess(self.payload, command, str(self.repo_a)))
                self.assertFalse(self.permits(command=command))
        for command in ['git push', 'git push origin', 'git push -u origin feature/x', 'git push --tags origin']:
            with self.subTest(command=command):
                self.assertTrue(self.permits(command=command))

    def test_enabled_fails_closed_outside_the_workspace(self):
        allowed, reason = consent.enabled('commit', '/')
        self.assertFalse(allowed)
        self.assertIn('COMMIT PERMISSION: OFF', reason)


class OrganizationTests(FlagStoreTests):
    """Flags are set per GitHub organization, the lowercase owner in a repository's `origin`; a repository override is
    an exclusion; `<folder>/*` targets are retired."""

    def setUp(self):
        super().setUp()
        self.wod = self.make('workbench/wod-hq/repo-w', 'https://github.com/WoD-HQ/repo-w.git')
        self.wod_inner = self.make('workbench/wod-hq/inner/repo-i', 'git@github.com:wod-hq/repo-i.git')
        self.other = self.make('workbench/other/repo-o', 'ssh://git@github.com/other/repo-o')
        self.bare = self.make('workbench/bare', None)

    def make(self, relative, origin):
        path = self.workspace / relative
        subprocess.run(['git', 'init', '--quiet', str(path)], check=True, capture_output=True)
        if origin:
            subprocess.run(['git', '-C', str(path), 'remote', 'add', 'origin', origin], check=True,
                           capture_output=True)
        return path

    def seed(self, repositories):
        """Adds keys the way an older engine wrote them, through the engine's own log."""
        with consent.locked(self.workspace):
            state, problem = consent.load(self.workspace)
            self.assertIsNone(problem)
            state['repositories'].update(repositories)
            consent.record(self.workspace, state, [], {'session_id': 'old', 'turn_id': 'old', 'prompt': 'seed',
                                                       'base': str(self.workspace)})

    def test_origin_owner_reads_every_github_url_form_in_any_case(self):
        urls = {'https://github.com/WoD-HQ/x.git': 'wod-hq', 'https://github.com/wod-hq/x': 'wod-hq',
                'https://x-access-token@github.com/Wod-Hq/x.git': 'wod-hq', 'git@github.com:wod-hq/x.git': 'wod-hq',
                'git@github.com:WOD-HQ/x': 'wod-hq', 'ssh://git@github.com/wod-hq/x.git': 'wod-hq',
                'ssh://git@github.com:22/Wod-HQ/x.git': 'wod-hq', 'git://github.com/wod-hq/x.git': 'wod-hq',
                'HTTPS://GitHub.com/wod-hq/x/': 'wod-hq',
                'https://gitlab.com/wod-hq/x.git': None, 'https://evilgithub.com/wod-hq/x.git': None,
                'https://github.com.evil.example/wod-hq/x.git': None, 'git@gitlab.com:wod-hq/x.git': None,
                'https://github.com/wod-hq': None, 'https://github.com/-bad/x.git': None,
                'https://github.com/' + 'a' * 40 + '/x.git': None, 'https://github.com/a/b/c.git': None,
                '/srv/git/x.git': None, 'file:///tmp/x.git': None, 'https://example.invalid/x.git': None}
        for index, (url, owner) in enumerate(urls.items()):
            with self.subTest(url=url):
                self.assertEqual(owner, consent.origin_owner(self.make(f'workbench/urls/r{index}', url)))

    def test_origin_is_read_from_the_file_without_a_subprocess_and_only_from_the_origin_remote(self):
        with patch.object(consent.subprocess, 'run', side_effect=AssertionError('no subprocess')):
            self.assertEqual('wod-hq', consent.origin_owner(self.wod))
            self.assertIsNone(consent.origin_owner(self.bare))
        subprocess.run(['git', '-C', str(self.bare), 'remote', 'add', 'upstream', 'https://github.com/other/x.git'],
                       check=True)
        self.assertIsNone(consent.origin_owner(self.bare))
        subprocess.run(['git', '-C', str(self.bare), 'remote', 'add', 'origin', 'https://github.com/wod-hq/x.git'],
                       check=True)
        self.assertEqual('wod-hq', consent.origin_owner(self.bare))

    def test_origin_follows_a_gitdir_file_and_a_linked_worktree(self):
        separate = self.workspace / 'workbench/separate'
        (self.workspace / 'gitdirs').mkdir()
        subprocess.run(['git', 'init', '--quiet', '--separate-git-dir', str(self.workspace / 'gitdirs/separate'),
                        str(separate)], check=True)
        self.assertTrue((separate / '.git').is_file())
        subprocess.run(['git', '-C', str(separate), 'remote', 'add', 'origin',
                        'https://github.com/wod-hq/separate.git'], check=True)
        self.assertEqual('wod-hq', consent.origin_owner(separate))
        git = ['git', '-C', str(self.wod), '-c', 'user.email=t@example.invalid', '-c', 'user.name=T',
               '-c', 'commit.gpgsign=false']
        subprocess.run([*git, 'commit', '--quiet', '--allow-empty', '-m', 'base'], check=True, capture_output=True)
        linked = self.workspace / 'workbench/linked'
        subprocess.run([*git, 'worktree', 'add', '--quiet', '--detach', str(linked)], check=True,
                       capture_output=True)
        self.assertEqual('wod-hq', consent.origin_owner(linked))
        self.directive('~git_on push org:wod-hq')
        self.assertTrue(self.on('push', linked))
        self.assertTrue(self.on('push', separate))

    def test_a_repository_without_a_github_origin_has_no_organization(self):
        self.directive('~git_on commit,push org:example org:wod-hq')
        for repo in (self.bare, self.repo_a):  # repository-a's origin is not on GitHub
            self.assertFalse(self.on('commit', repo))
        self.directive('~git_on commit *')
        self.assertTrue(self.on('commit', self.bare))
        self.assertIn('commit ON (default)', consent.session_status(str(self.bare)))
        self.directive('~git_off commit ' + str(self.bare))
        self.assertFalse(self.on('commit', self.bare))

    def test_an_organization_flag_reaches_every_repository_of_the_owner_present_and_future(self):
        reply = self.directive('~git_on commit,push org:WoD-HQ')
        self.assertIn('organization wod-hq', reply)
        self.assertEqual({'commit': True, 'push': True}, self.state()['organizations']['wod-hq'])
        self.assertEqual({}, self.state()['repositories'])
        self.assertEqual([{'target': 'org:wod-hq', 'kind': 'commit', 'value': True},
                          {'target': 'org:wod-hq', 'kind': 'push', 'value': True}], self.entries()[-1]['changes'])
        later = self.make('workbench/wod-hq/later', 'https://github.com/wod-hq/later.git')
        for repo in (self.wod, self.wod_inner, later):
            with self.subTest(repo=repo):
                self.assertTrue(self.on('commit', repo))
                self.assertTrue(self.on('push', repo))
        for repo in (self.other, self.bare, self.repo_a):
            with self.subTest(repo=repo):
                self.assertFalse(self.on('commit', repo))
                self.assertFalse(self.on('push', repo))
        self.directive('~git_off push org:wod-hq')
        self.assertFalse(self.on('push', later))
        self.assertTrue(self.on('commit', later))
        # an organization needs no checked-out repository
        self.assertIn('organization not-cloned', self.directive('~git_on push org:not-cloned'))
        self.assertTrue(consent.organization('push', 'not-cloned')[0])

    def test_a_bad_organization_name_changes_nothing(self):
        for name in ['org:', 'org:-x', 'org:a/b', 'org:' + 'a' * 40, 'org:wod_hq', 'org:wod.hq', 'org:wod-hq:x',
                     'org:wod hq']:
            with self.subTest(name=name):
                self.directive('~git_on push ' + name)
                self.assertIsNone(self.state_bytes())
        for text in ['~git_on push org:wod-hq org:-x', '~git_on push org:wod-hq ' + str(self.workspace / 'missing')]:
            with self.subTest(text=text):
                self.directive(text)
                self.assertIsNone(self.state_bytes())

    def test_precedence_is_repository_then_organization_then_default(self):
        self.directive('~git_on push *')
        self.directive('~git_off push org:wod-hq')
        self.assertTrue(self.on('push', self.repo_a))
        self.assertTrue(self.on('push', self.other))
        self.assertFalse(self.on('push', self.wod))
        self.assertFalse(self.on('push', self.wod_inner))
        self.directive('~git_on push ' + str(self.wod))  # a repository override beats its organization
        self.assertTrue(self.on('push', self.wod))
        self.assertFalse(self.on('push', self.wod_inner))
        self.directive('~git_off push ' + str(self.other))  # an exclusion under the default
        self.assertFalse(self.on('push', self.other))
        # each kind falls through on its own: commit skips the organization that only sets push
        self.directive('~git_on commit org:wod-hq')
        self.assertTrue(self.on('commit', self.wod_inner))
        self.assertFalse(self.on('commit', self.repo_a))
        self.assertFalse(self.on('commit', self.other))

    def test_a_repository_off_override_excludes_it_from_an_on_organization(self):
        self.directive('~git_on commit,push org:wod-hq')
        self.directive('~git_off push ' + str(self.wod))
        self.assertFalse(self.on('push', self.wod))
        self.assertTrue(self.on('commit', self.wod))
        self.assertTrue(self.on('push', self.wod_inner))
        self.directive('~git_off all org:wod-hq')
        self.assertFalse(self.on('commit', self.wod_inner))
        self.assertEqual({'commit': False, 'push': False}, self.state()['organizations']['wod-hq'])

    def test_every_directive_form_takes_an_organization_target(self):
        self.assertEqual([('on', 'org:Wod-HQ', 'commit')], consent.directives('~commit_on org:Wod-HQ'))
        self.assertEqual([('off', 'org:x', 'push')], consent.directives('~push_off org:x'))
        self.assertEqual([('status', 'org:x', 'push')], consent.directives('~push_status org:x'))
        self.assertEqual([('on', 'org:x', 'commit'), ('on', 'org:x', 'push')],
                         consent.directives(r'\~git\_on commit,push org:x'))
        self.assertEqual([('off', 'org:x', 'commit'), ('off', 'org:x', 'push')],
                         consent.directives('~git_off all org:x'))
        self.assertEqual([('status', 'org:x', kind) for kind in consent.KINDS],
                         consent.directives('~git_status org:x'))
        self.assertEqual([('clear', 'org:x', kind) for kind in consent.KINDS],
                         consent.directives(r'\~git\_clear org:x'))
        self.directive('~commit_on org:wod-hq')
        self.assertEqual({'commit': True}, self.state()['organizations']['wod-hq'])
        self.directive('~push_on org:wod-hq')
        self.directive(r'\~commit\_off org:wod-hq')
        self.assertEqual({'commit': False, 'push': True}, self.state()['organizations']['wod-hq'])
        self.assertIn('PUSH PERMISSION: ON for organization wod-hq', self.directive('~push_status org:wod-hq'))
        self.directive('~git_on commit org:wod-hq ' + str(self.repo_a))
        self.assertEqual([{'target': 'org:wod-hq', 'kind': 'commit', 'value': True},
                          {'target': 'repository-a', 'kind': 'commit', 'value': True}],
                         self.entries()[-1]['changes'])

    def test_status_names_the_source_of_every_flag_and_never_writes(self):
        self.directive('~git_on push org:wod-hq')
        self.directive('~git_off push ' + str(self.wod_inner))
        original = self.state_bytes()
        repo = self.directive('~git_status ' + str(self.wod))
        self.assertIn('push ON (org wod-hq)', repo)
        self.assertIn('commit OFF (default)', repo)
        self.assertIn('push OFF (override)', self.directive('~git_status ' + str(self.wod_inner)))
        org = self.directive('~git_status org:wod-hq')
        self.assertIn('GIT FLAGS for org:wod-hq', org)
        self.assertIn('commit OFF (default) · push ON (org wod-hq)', org)
        self.assertIn('workbench/wod-hq/inner/repo-i (push OFF)', org)
        self.assertNotIn('repository-a', org)
        self.assertIn('PUSH PERMISSION: ON for organization wod-hq', self.directive('~push_status org:wod-hq'))
        self.assertIn('COMMIT PERMISSION: OFF', self.directive('~commit_status org:wod-hq'))
        overview = self.directive('~git_status *')
        self.assertIn('- * default: commit OFF · push OFF (default)', overview)
        self.assertIn('- org:wod-hq: push ON (org wod-hq)', overview)
        self.assertIn('- workbench/wod-hq/inner/repo-i: push OFF (override)', overview)
        self.assertIn('push ON (org wod-hq)', consent.session_status(str(self.wod)))
        self.assertEqual(original, self.state_bytes())

    def test_folder_targets_are_retired_and_void_the_directive(self):
        for text in ['~git_on push workbench/wod-hq/*', '~git_off push workbench/*', '~git_status workbench/wod-hq/*',
                     '~push_on workbench/wod-hq/*', '~commit_status workbench/*', '~git_clear workbench/wod-hq/*',
                     '~git_on push ./*', '~git_on push ' + str(self.workspace) + '/*',
                     '~git_on push ' + str(self.repo_a) + ' workbench/wod-hq/*', '~git_on push * workbench/*']:
            with self.subTest(text=text):
                reply = self.directive(text)
                self.assertIn('retired', reply)
                self.assertIn('org:<owner>', reply)
                self.assertIsNone(self.state_bytes())

    def test_legacy_folder_keys_are_ignored_listed_and_removed_by_clear_repos(self):
        self.directive('~git_on commit ' + str(self.repo_a))
        self.seed({'workbench/wod-hq/*': {'commit': True, 'push': True}, 'workbench/*': {'push': True}})
        self.assertIsNone(consent.load(self.workspace)[1])
        for repo in (self.wod, self.wod_inner, self.other, self.bare):
            with self.subTest(repo=repo):
                self.assertFalse(self.on('commit', repo))
                self.assertFalse(self.on('push', repo))
        self.assertIn('push OFF (default)', self.directive('~git_status ' + str(self.wod)))
        overview = self.directive('~git_status *')
        self.assertIn('- workbench/wod-hq/*: commit ON · push ON (legacy folder, ignored)', overview)
        self.assertIn('- workbench/*: push ON (legacy folder, ignored)', overview)
        self.assertIn('- repository-a: commit ON (override)', overview)
        reply = self.directive('~git_clear repos')
        self.assertIn('3 repository override(s)', reply)
        self.assertEqual({}, self.state()['repositories'])

    def test_git_clear_removes_a_repository_override_and_falls_through_to_its_organization(self):
        self.directive('~git_on commit,push org:wod-hq')
        self.directive('~git_off push ' + str(self.wod))
        self.assertFalse(self.on('push', self.wod))
        reply = self.directive('~git_clear ' + str(self.wod))
        self.assertIn('Cleared the override of', reply)
        self.assertIn('push ON (org wod-hq)', reply)
        self.assertEqual({}, self.state()['repositories'])
        self.assertEqual([{'target': 'workbench/wod-hq/repo-w', 'kind': 'push', 'value': None}],
                         self.entries()[-1]['changes'])
        self.assertTrue(self.on('push', self.wod))
        self.directive('~git_on commit,push ' + str(self.wod_inner))
        reply = self.directive('~git_clear ' + str(self.wod_inner) + ' ' + str(self.wod))
        self.assertIn('No override of', reply)
        self.assertEqual(['commit', 'push'], [made['kind'] for made in self.entries()[-1]['changes']])

    def test_git_clear_removes_an_organization_override_and_falls_through_to_the_default(self):
        self.directive('~git_on push *')
        self.directive('~git_off push org:wod-hq')
        self.assertFalse(self.on('push', self.wod))
        self.assertIn('Cleared the override of organization wod-hq', self.directive('~git_clear org:WoD-HQ'))
        self.assertEqual({}, self.state()['organizations'])
        self.assertTrue(self.on('push', self.wod))
        self.assertEqual({'commit': False, 'push': True}, self.state()['defaults'])

    def test_git_clear_repos_removes_only_repository_overrides_in_one_log_entry(self):
        self.directive('~git_on commit,push org:wod-hq')
        self.directive('~git_on push *')
        self.directive('~git_off push ' + str(self.wod))
        self.directive('~git_on commit ' + str(self.repo_a))
        revision = self.state()['revision']
        self.directive('~git_clear repos')
        state = self.state()
        self.assertEqual(revision + 1, state['revision'])
        self.assertEqual({}, state['repositories'])
        self.assertEqual({'commit': True, 'push': True}, state['organizations']['wod-hq'])
        self.assertEqual({'commit': False, 'push': True}, state['defaults'])
        self.assertEqual({'workbench/wod-hq/repo-w', 'repository-a'},
                         {made['target'] for made in self.entries()[-1]['changes']})
        self.assertIsNone(consent.load(self.workspace)[1])

    def test_git_clear_never_grants_by_itself(self):
        self.assertIn('nothing to clear', self.directive('~git_clear repos'))
        self.assertIn('nothing to clear', self.directive('~git_clear org:wod-hq ' + str(self.wod)))
        self.assertIsNone(self.state_bytes())  # nothing to change, nothing written
        self.directive('~git_on push ' + str(self.wod))
        self.directive('~git_on push org:wod-hq')
        self.directive('~git_clear ' + str(self.wod) + ' org:wod-hq')
        for repo in (self.wod, self.wod_inner):
            self.assertFalse(self.on('push', repo))
        self.directive('~git_on commit org:wod-hq')
        self.directive('~git_clear ' + str(self.wod))  # no override left: the organization keeps its own
        self.assertTrue(self.on('commit', self.wod))
        self.assertFalse(self.on('push', self.wod))

    def test_git_clear_obeys_the_consent_rules(self):
        for text in ['~git_clear', '~git_clear repos repos', 'please ~git_clear repos', '~git_clear repos\nthanks',
                     '> ~git_clear repos', '`~git_clear repos`', '```\n~git_clear repos\n```']:
            with self.subTest(text=text):
                self.assertIsNone(consent.directives(text))
        self.directive('~git_on push ' + str(self.wod))
        original = self.state_bytes()
        for text in ['~git_clear *', '~git_clear push', '~git_clear ' + str(self.wod) + ' missing-repo',
                     '~git_clear org:-x', '~git_clear workbench/wod-hq']:
            with self.subTest(text=text):
                self.directive(text)
                self.assertEqual(original, self.state_bytes())
        for event in ['PreToolUse', 'PostToolUse', 'Stop', 'SessionStart', None]:
            with self.subTest(event=event):
                self.directive('~git_clear repos', dict(self.payload, hook_event_name=event, turn_id='event'))
                self.assertEqual(original, self.state_bytes())
        for field, value in [('session_id', None), ('session_id', ''), ('turn_id', None), ('turn_id', '')]:
            with self.subTest(field=field, value=value):
                self.directive('~git_clear repos', dict(self.payload, **{field: value}))
                self.assertEqual(original, self.state_bytes())
        replayed = dict(self.payload, turn_id='clear-once')
        self.directive('~git_clear repos', replayed)
        self.assertEqual({}, self.state()['repositories'])
        self.directive('~git_on push ' + str(self.wod))
        self.assertIn('already recorded', self.directive('~git_clear repos', replayed))
        self.assertTrue(self.on('push', self.wod))

    def test_git_clear_is_refused_while_the_store_is_invalid(self):
        self.directive('~git_on push ' + str(self.wod))
        self.tamper(defaults={'commit': True, 'push': False})
        tampered = self.state_bytes()
        self.assertIn('unchanged', self.directive('~git_clear repos'))
        self.assertEqual(tampered, self.state_bytes())

    def test_organization_and_creation_read_the_override_of_the_owner_alone(self):
        self.directive('~git_on push *')
        self.assertFalse(consent.organization('push', 'wod-hq')[0])
        self.directive('~git_on push org:wod-hq')
        self.assertTrue(consent.organization('push', 'wod-hq')[0])
        self.assertTrue(consent.organization('push', 'WoD-HQ')[0])
        self.assertFalse(consent.organization('commit', 'wod-hq')[0])
        self.assertFalse(consent.organization('push', 'other')[0])
        for owner in ('', 'a/b', '-x', 'x' * 40, None):
            with self.subTest(owner=owner):
                self.assertFalse(consent.organization('push', owner)[0])
        group = self.workspace / 'workbench/wod-hq'
        self.assertTrue(consent.creation('push', 'wod-hq', str(group / 'new-repo'))[0])
        self.assertTrue(consent.creation('push', 'wod-hq', 'workbench/wod-hq/inner/new-repo')[0])
        self.assertTrue(consent.creation('push', 'wod-hq')[0])
        (group / 'empty').mkdir()
        self.assertTrue(consent.creation('push', 'wod-hq', str(group / 'empty'))[0])
        (group / 'taken').mkdir()
        (group / 'taken/notes.md').write_text('x')
        for path in (group / 'taken', self.wod, Path('/tmp/elsewhere-repo'), self.workspace,
                     self.workspace / 'workbench/../../outside'):
            with self.subTest(path=path):
                allowed, reason = consent.creation('push', 'wod-hq', str(path))
                self.assertFalse(allowed)
                self.assertIn('PUSH PERMISSION: OFF', reason)
        self.assertFalse(consent.creation('push', 'other', str(group / 'new-repo'))[0])
        self.directive('~git_off push org:wod-hq')
        self.assertFalse(consent.creation('push', 'wod-hq', str(group / 'new-repo'))[0])

    def test_an_organization_is_recorded_in_the_store_that_owns_the_directive(self):
        inner = self.workspace / 'workbench/inner-ws'
        product = self.make('workbench/inner-ws/workbench/x/product', 'https://github.com/wod-hq/product.git')
        subprocess.run(['git', 'init', '--quiet', str(inner)], check=True, capture_output=True)
        (inner / '.claude').mkdir()
        with patch.object(consent, 'ROOT', inner):
            consent.prompt(dict(self.payload, prompt='~git_on push org:wod-hq', turn_id='inner-1'))
        inner_state = json.loads((inner / '.claude/git-flags.json').read_text())
        self.assertEqual({'push': True}, inner_state['organizations']['wod-hq'])
        self.assertTrue(self.on('push', product))
        self.assertFalse(self.on('push', self.wod))
        self.directive('~git_on commit org:wod-hq')
        self.assertFalse(self.on('commit', product))
        self.assertTrue(self.on('commit', self.wod))


class SchemaTests(FlagStoreTests):
    """Version 4 adds the `organizations` map; a version 3 store reads as version 4 until the next directive writes."""

    def forge_v3(self):
        state = {'schema_version': 3, 'workspace': str(self.workspace), 'revision': 1,
                 'defaults': {'commit': False, 'push': True},
                 'repositories': {'repository-a': {'commit': True}, 'workbench/old/*': {'push': True}},
                 'seen_consents': [], 'log_head': None}
        entry = {'revision': 1, 'at': '2026-12-01T00:00:00+00:00', 'changes': [], 'session_id': 'old',
                 'turn_id': 'old', 'prompt': '~commit_on repository-a', 'base': str(self.workspace),
                 'state': consent.digest(consent.body(state)), 'prev': None}
        entry['hash'] = consent.digest(entry)
        state['log_head'] = entry['hash']
        self.store.write_text(json.dumps(state))
        self.log.write_text(json.dumps(entry) + '\n')
        return state, entry

    def test_a_v3_store_reads_as_v4_without_writing_and_the_next_directive_upgrades_it(self):
        old, first = self.forge_v3()
        stored, logged = self.state_bytes(), self.log.read_bytes()
        state, problem = consent.load(self.workspace)
        self.assertIsNone(problem)
        self.assertEqual((4, {}), (state['schema_version'], state['organizations']))
        self.assertEqual(old['repositories'], state['repositories'])
        self.assertTrue(self.on('commit', self.repo_a))
        self.assertTrue(self.on('push', self.repo_b))
        self.assertIn('commit ON (override) · push ON (default)', consent.session_status(str(self.repo_a)))
        self.assertEqual((stored, logged), (self.state_bytes(), self.log.read_bytes()))
        self.directive('~git_on commit org:wod-hq')
        upgraded = self.state()
        self.assertEqual((4, 2, {'commit': True}), (upgraded['schema_version'], upgraded['revision'],
                                                    upgraded['organizations']['wod-hq']))
        self.assertEqual(old['repositories'], upgraded['repositories'])
        self.assertEqual(first['hash'], self.entries()[1]['prev'])
        self.assertIsNone(consent.load(self.workspace)[1])

    def test_a_tampered_v3_store_still_reads_every_flag_off(self):
        old, _ = self.forge_v3()
        self.store.write_text(json.dumps(dict(old, defaults={'commit': True, 'push': True})))
        self.assertIsNotNone(consent.load(self.workspace)[1])
        self.assertFalse(self.on('push', self.repo_b))
        self.store.write_text(json.dumps(dict(old, organizations={})))  # a v3 store holds no organizations
        self.assertIsNotNone(consent.load(self.workspace)[1])

    def test_a_store_that_fails_the_v4_schema_is_invalid(self):
        good = consent.empty(self.workspace, revision=1, head='h')
        good['organizations'] = {'wod-hq': {'push': True}}
        self.assertTrue(consent.valid_store(good, self.workspace))
        for bad in [{'organizations': {'Wod-HQ': {'push': True}}}, {'organizations': {'wod-hq': {}}},
                    {'organizations': {'wod-hq': {'push': 'yes'}}}, {'organizations': {'wod_hq': {'push': True}}},
                    {'organizations': {'wod-hq': {'config': True}}}, {'organizations': []},
                    {'organizations': {'-x': {'push': True}}}, {'schema_version': 3}, {'schema_version': 5}]:
            with self.subTest(bad=bad):
                self.assertFalse(consent.valid_store({**good, **bad}, self.workspace))
        without = {name: value for name, value in good.items() if name != 'organizations'}
        self.assertFalse(consent.valid_store(without, self.workspace))
        self.assertFalse(consent.valid_store({**without, 'schema_version': 4}, self.workspace))
        self.assertEqual(without, consent.upgraded(without))  # only a version 3 store upgrades
        self.assertEqual(good, consent.upgraded(good))


class IntegrityTests(FlagStoreTests):
    def test_a_hand_edited_store_reads_every_flag_off(self):
        self.enable(self.repo_a)
        original = self.state()
        for field, value in [('defaults', {'commit': True, 'push': True}),
                             ('repositories', dict(original['repositories'], **{'repository-b': {'push': True}})),
                             ('revision', original['revision'] + 1), ('schema_version', 2), ('workspace', '/'),
                             ('log_head', 'f' * 64), ('seen_consents', 'not-a-list'),
                             ('organizations', {'wod-hq': {'push': True}})]:
            with self.subTest(field=field):
                self.store.write_text(json.dumps(dict(original, **{field: value})))
                self.assertFalse(self.permits())
                self.assertFalse(self.on('push', self.repo_b))
                self.assertIn('invalid', consent.status(str(self.repo_a)).lower())
        for content in ['broken json', 'null', '[]', '{}']:
            with self.subTest(content=content):
                self.store.write_text(content)
                self.assertFalse(self.permits())
                self.assertEqual(content, self.store.read_text())

    def test_a_hand_edited_log_reads_every_flag_off(self):
        self.enable(self.repo_a)
        self.enable_push(self.repo_a)
        lines = self.log.read_text().splitlines(keepends=True)
        for edited in [lines[1:], lines[:1], [lines[0].replace('"commit"', '"push"'), lines[1]], ['{nope\n'] + lines]:
            with self.subTest(edited=edited):
                self.log.write_text(''.join(edited))
                self.assertFalse(self.permits())
                self.assertIsNotNone(consent.load(self.workspace)[1])
        self.log.unlink()
        self.assertFalse(self.permits())

    def test_on_is_refused_while_the_store_is_invalid(self):
        self.enable()
        self.tamper(defaults={'commit': True, 'push': False})
        tampered = self.state_bytes()
        self.assertIn('unchanged', self.enable_push())
        self.assertEqual(tampered, self.state_bytes())
        self.assertFalse(self.permits())

    def test_an_off_directive_resets_an_invalid_store_and_keeps_the_evidence(self):
        self.enable(self.repo_a)
        self.enable(self.repo_b)
        self.tamper(defaults={'commit': True, 'push': True})
        broken = self.log.read_text()
        reply = self.disable_push(self.repo_b)
        self.assertIn('restarts with every flag OFF', reply)
        self.assertIsNone(consent.load(self.workspace)[1])
        self.assertFalse(self.on('commit', self.repo_a))
        self.assertFalse(self.on('commit', self.repo_b))
        self.assertTrue(self.log.read_text().startswith(broken))
        self.assertTrue(self.entries()[-1]['repair'])
        self.enable()
        self.assertTrue(self.permits())
        self.assertIsNone(consent.load(self.workspace)[1])

    def test_a_deleted_store_reads_off_and_the_log_continues(self):
        self.enable()
        self.store.unlink()
        self.assertFalse(self.permits())
        self.enable()
        self.assertTrue(self.permits())
        self.assertEqual(self.entries()[0]['hash'], self.entries()[1]['prev'])

    def test_symbolic_store_or_log_is_never_trusted_or_written_through(self):
        self.enable()
        outside = self.workspace / 'outside.json'
        outside.write_bytes(self.store.read_bytes())
        self.store.unlink()
        self.store.symlink_to(outside)
        self.assertFalse(self.permits())
        original, entries = outside.read_bytes(), len(self.entries())
        self.assertIn('unchanged', self.disable())
        self.assertTrue(self.store.is_symlink())
        self.assertEqual((original, entries), (outside.read_bytes(), len(self.entries())))

    def test_a_log_without_its_last_newline_still_takes_the_next_entry(self):
        self.enable()
        self.log.write_bytes(self.log.read_bytes().rstrip(b'\n'))
        self.enable_push()
        self.assertIsNone(consent.load(self.workspace)[1])
        self.assertTrue(self.on('push'))

    def test_copying_another_workspace_store_never_grants(self):
        self.enable()
        other = Path(tempfile.mkdtemp(prefix='other-workspace-')).resolve()
        self.addCleanup(lambda: subprocess.run(['rm', '-rf', str(other)]))
        (other / '.claude').mkdir()
        (other / '.claude/git-flags.json').write_bytes(self.store.read_bytes())
        (other / '.claude/git-flags.log').write_bytes(self.log.read_bytes())
        subprocess.run(['git', 'init', '--quiet', str(other / 'repository-a')], check=True)
        with patch.object(consent, 'ROOT', other):
            self.assertFalse(consent.enabled('commit', str(other / 'repository-a'))[0])


class NestedWorkspaceTests(FlagStoreTests):
    def setUp(self):
        super().setUp()
        self.inner = self.workspace / 'workbench/inner-ws'
        self.inner_repo = self.inner / 'workbench/product'
        for repo in (self.inner, self.inner_repo):
            subprocess.run(['git', 'init', '--quiet', str(repo)], check=True)

    def test_without_its_own_store_a_nested_workspace_falls_under_the_outer_store(self):
        self.directive('~commit_on ' + str(self.inner_repo))
        self.assertTrue(self.on('commit', self.inner_repo))
        self.assertIn('workbench/inner-ws/workbench/product', self.state()['repositories'])

    def test_a_nested_store_owns_its_repositories_and_its_own_default(self):
        (self.inner / '.claude').mkdir()
        with patch.object(consent, 'ROOT', self.inner):
            consent.prompt(dict(self.payload, prompt='~git_on commit *', turn_id='inner-1'))
        self.assertTrue(self.on('commit', self.inner_repo))
        self.assertFalse(self.on('commit', self.repo_a))
        self.directive('~git_on push *')
        self.assertFalse(self.on('push', self.inner_repo))
        self.directive('~push_on ' + str(self.inner_repo))
        inner_state = json.loads((self.inner / '.claude/git-flags.json').read_text())
        self.assertEqual({'push': True}, inner_state['repositories']['workbench/product'])
        self.assertTrue(self.on('push', self.inner_repo))
        self.assertIn(str(self.workspace), json.loads(
            (self.inner / '.claude/git-flags.log').read_text().splitlines()[-1])['base'])


class CliTests(FlagStoreTests):
    def run_cli(self, *args):
        with patch.object(sys, 'argv', ['commit_permission.py', *args]):
            with contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()):
                try:
                    consent.main()
                except SystemExit as exit:
                    return exit.code, output.getvalue()
        return 0, output.getvalue()

    def test_cli_exposes_status_without_mutation_commands(self):
        self.enable()
        original = self.state_bytes()
        for args in [('on', '--repo', str(self.repo_a)), ('off', '--repo', str(self.repo_a)),
                     ('status', '--repo', str(self.repo_a), '--session', 'chat-a')]:
            with self.subTest(args=args):
                self.assertNotEqual(0, self.run_cli(*args)[0])
                self.assertEqual(original, self.state_bytes())

    def test_cli_status_lists_both_flags_and_the_overview(self):
        self.enable_push()
        code, output = self.run_cli('status', '--repo', str(self.repo_a))
        self.assertEqual(0, code)
        self.assertIn('COMMIT PERMISSION: OFF', output)
        self.assertIn('PUSH PERMISSION: ON', output)
        self.assertIn('* default', self.run_cli('status', '--repo', '*')[1])

    def test_cli_status_prints_the_store_with_source_labels_and_reads_an_organization(self):
        self.directive('~git_on commit *')
        self.directive('~git_on push org:wod-hq')
        self.directive('~git_off push ' + str(self.repo_a))
        code, output = self.run_cli('status', '--repo', '*')
        self.assertEqual(0, code)
        self.assertIn('- * default: commit ON · push OFF (default)', output)
        self.assertIn('- org:wod-hq: push ON (org wod-hq)', output)
        self.assertIn('- repository-a: push OFF (override)', output)
        code, output = self.run_cli('status', '--repo', 'org:wod-hq')
        self.assertEqual(0, code)
        self.assertIn('PUSH PERMISSION: ON for organization wod-hq', output)
        for target in ('workbench/group/*', 'org:', 'org:-x'):
            with self.subTest(target=target):
                self.assertNotEqual(0, self.run_cli('status', '--repo', target)[0])


if __name__ == '__main__':
    unittest.main()
