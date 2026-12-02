"""Offline tests for the style hooks: per-turn pulse, chat markers, reply checker.

Workspace-agnostic: the same file runs in every workspace that carries the hooks.
"""

import importlib.util
import itertools
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOOKS = ROOT / '.claude' / 'hooks'
BANNER = 'CHAT MARKERS —'
REPLY = '### Queue\n\n- 2 / 4 from hooks\n\n---\n\n- Verdict.\n- Changed two files.\n- Which one first?'
_ids = itertools.count(1)


def prompt_row(text='do it', origin='human'):
    row = {'type': 'user', 'uuid': 'u%d' % next(_ids), 'message': {'role': 'user', 'content': text}}
    if origin:
        row['origin'] = {'kind': origin}
    return row


def text_row(text):
    return {'type': 'assistant', 'uuid': 'a%d' % next(_ids),
            'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': text}]}}


def tool_rows():
    tid = 't%d' % next(_ids)
    return [{'type': 'assistant', 'uuid': 'a%d' % next(_ids),
             'message': {'role': 'assistant',
                         'content': [{'type': 'tool_use', 'id': tid, 'name': 'Bash', 'input': {}}]}},
            {'type': 'user', 'uuid': 'r%d' % next(_ids), 'toolUseResult': {},
             'message': {'role': 'user',
                         'content': [{'type': 'tool_result', 'tool_use_id': tid, 'content': 'ok'}]}}]


class StyleHookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT), TMPDIR=self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def run_hook(self, command, **payload):
        payload.setdefault('session_id', 'style-test')
        result = subprocess.run(command, input=json.dumps(payload), text=True,
                                capture_output=True, env=self.env, cwd=self.temp.name)
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    def prompt(self, text):
        return self.run_hook(['bash', str(HOOKS / 'style-pulse.sh')], prompt=text)

    def check(self, event, **payload):
        return self.run_hook(['python3', str(HOOKS / 'check-style.py')],
                             hook_event_name=event, **payload)

    def test_pulse_every_turn_without_full_ruleset(self):
        for _ in range(12):
            text = self.prompt('continue')
            self.assertIn('LENGTH (enforce)', text)
            self.assertNotIn('# Response Style', text)
            self.assertNotIn('BROKEN', text)

    def test_event_turn_line_on_task_notification(self):
        text = self.prompt('<task-notification>\n<status>completed</status>\n</task-notification>')
        self.assertIn('EVENT TURN', text)
        self.assertIn('LENGTH (enforce)', text)
        self.assertNotIn('BROKEN', text)

    def test_event_turn_line_on_subagent_hand_back(self):
        text = self.prompt('[Subagent hand-back]\ndone: 4 files changed')
        self.assertIn('EVENT TURN', text)
        self.assertNotIn('BROKEN', text)

    def test_plain_prompt_has_no_event_turn_line(self):
        text = self.prompt('continue with the hook port')
        self.assertNotIn('EVENT TURN', text)
        self.assertIn('LENGTH (enforce)', text)

    def test_dash_markers_fire_known_only(self):
        self.assertIn('`-how` — mechanism', self.prompt('Explain -how'))
        self.assertNotIn(BANNER, self.prompt('run ls -la, then re-check -- done'))

    def test_tilde_chat_marker_is_reported_unknown(self):
        text = self.prompt('old habit ~how')
        self.assertIn('UNKNOWN CHAT MARKER', text)
        self.assertNotIn('`-how` — mechanism', text)

    def test_pasted_fenced_and_quoted_markers_never_fire(self):
        for text in ['<pasted_content id="a">\n-how\n</pasted_content id="a">',
                     '```\n-how\n```\n> -how\nUse `-how` literally.']:
            with self.subTest(text=text):
                self.assertNotIn(BANNER, self.prompt(text))

    def test_surplus_marker_fires_only_when_typed(self):
        self.assertIn('`-surplus` — the weekly window has room', self.prompt('Take the backlog -surplus'))
        relayed = '<cross-session-message from="otto">\n-surplus\n</cross-session-message>'
        self.assertNotIn(BANNER, self.prompt(relayed))

    def test_agent_reports_and_double_backtick_spans_never_fire(self):
        for text in ['<agent-message from="a1">\n  report -how\n</agent-message>',
                     'starts with ``-how` and more``']:
            with self.subTest(text=text):
                self.assertNotIn(BANNER, self.prompt(text))

    def test_long_prompt_with_emoji_and_cyrillic_still_scans_markers(self):
        line = 'Привет, мир 🚀 это длинный абзац для проверки сканера. ' * 12
        text = '\n'.join([line] * 28) + '\nобъясни -how'
        self.assertGreater(len(text.encode('utf-8')), 30000)
        out = self.prompt(text)
        self.assertIn('`-how` — mechanism', out)
        self.assertNotIn('MARKER HOOK BROKEN', out)

    def test_long_reply_is_flagged_once(self):
        self.check('Stop', last_assistant_message='\n'.join('- line %d' % i for i in range(21)))
        verdict = self.check('UserPromptSubmit', prompt='continue')
        self.assertIn('reply length: 21 lines', verdict)
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_short_reply_without_plan_passes(self):
        self.check('Stop', last_assistant_message='- One.\n- Two.\n- Three.\n- Four.\n- Five.')
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_prose_and_sixteen_word_bullet_are_flagged(self):
        reply = 'A short prose answer.\n- Verdict.\n- ' + ' '.join(['word'] * 16)
        self.check('Stop', last_assistant_message=reply)
        verdict = self.check('UserPromptSubmit', prompt='continue')
        self.assertIn('chat text outside bullets', verdict)
        self.assertIn('bullet cap 15 words', verdict)

    def cap_verdict(self, reply):
        self.check('Stop', last_assistant_message=reply)
        return self.check('UserPromptSubmit', prompt='continue')

    def test_first_bullet_runs_to_twenty_words(self):
        self.assertNotIn('bullet cap', self.cap_verdict('- ' + ' '.join(['word'] * 18) + '\n- Two.'))

    def test_first_bullet_past_twenty_words_is_flagged(self):
        self.assertIn('bullet cap 15 words', self.cap_verdict('- ' + ' '.join(['word'] * 22)))

    def test_second_bullet_keeps_fifteen_word_cap(self):
        verdict = self.cap_verdict('- Verdict.\n- ' + ' '.join(['word'] * 18))
        self.assertIn('bullet cap 15 words: 1 bullet(s) over', verdict)

    def test_first_body_bullet_after_queue_runs_to_twenty_words(self):
        reply = '### Queue\n\n- 1 / 2 from ui\n\n---\n\n- ' + ' '.join(['word'] * 18)
        self.assertNotIn('bullet cap', self.cap_verdict(reply))
        verdict = self.cap_verdict(reply + '\n- ' + ' '.join(['word'] * 16))
        self.assertIn('bullet cap 15 words: 1 bullet(s) over', verdict)
        self.assertIn('16 words', verdict)

    def test_opening_queue_passes_with_long_counter_line(self):
        reply = ('### Queue\n\n'
                 '- 5 / 15 from ui re-design · 2 open · open: which breakpoint owns the overflow\n'
                 '- 7 / 17 (+2) from models renaming\n\n---\n\n- Verdict.\n- Which breakpoint owns it?')
        self.check('Stop', last_assistant_message=reply)
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_queue_then_plan_then_rule_passes(self):
        reply = ('### Queue\n\n- 1 / 2 from ui\n\n### Plan\n\n- ✅ Audited rules\n- ✅ Ported hooks\n'
                 '- 🔄 Discuss the point\n- ⬜ Implement agreed changes\n\n---\n\n- Verdict.')
        self.check('Stop', last_assistant_message=reply)
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_queue_shape_is_flagged(self):
        cases = {'empty block': '### Queue\n\n---\n\n- Verdict.',
                 'not `{remaining}': '### Queue\n\n- ui re-design, five left\n\n---\n\n- Verdict.',
                 'pool at 0': '### Queue\n\n- 0 / 4 from models renaming\n\n---\n\n- Verdict.',
                 "not the reply's first block": '- Verdict.\n\n### Queue\n\n- 1 / 2 from ui',
                 'no `---` rule': '### Queue\n\n- 1 / 2 from ui\n\n### Notes\n\n- Verdict.'}
        for finding, reply in cases.items():
            with self.subTest(finding=finding):
                self.check('Stop', last_assistant_message=reply)
                self.assertIn(finding, self.check('UserPromptSubmit', prompt='continue'))

    # ------------------------------------------------------------ compose backstop

    def transcript(self, rows):
        path = Path(self.temp.name) / ('t%d.jsonl' % next(_ids))
        path.write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf-8')
        return str(path)

    def stop(self, path, final='- Done.', active=False):
        return self.check('Stop', transcript_path=path, stop_hook_active=active,
                          last_assistant_message=final)

    def multipart(self):
        return [prompt_row(), text_row(REPLY), *tool_rows(), text_row(REPLY), *tool_rows(),
                text_row(REPLY)]

    def test_multipart_turn_continues_once(self):
        path = self.transcript(self.multipart())
        out = json.loads(self.stop(path, final=REPLY))
        context = out['hookSpecificOutput']['additionalContext']
        self.assertEqual('Stop', out['hookSpecificOutput']['hookEventName'])
        self.assertNotIn('decision', out)
        self.assertIn('Consolidated answer', context)
        self.assertIn('mid-turn text: 2 of 2 message(s)', context)
        self.assertIn('`### Queue` / `### Plan` in 2', context)
        # Continued reply: stop_hook_active set -> silent.
        self.assertEqual('', self.stop(path, active=True))
        # Flag lost: the latch on the turn start still holds it to one.
        self.assertEqual('', self.stop(path))

    def test_stop_hook_active_never_continues(self):
        self.assertEqual('', self.stop(self.transcript(self.multipart()), active=True))

    def test_single_reply_turn_is_silent(self):
        rows = [prompt_row(), text_row('Checking the hook.'), *tool_rows(),
                text_row('Running the tests.'), *tool_rows(), text_row(REPLY)]
        self.assertEqual('', self.stop(self.transcript(rows), final=REPLY))

    def test_final_text_after_last_tool_is_never_midturn(self):
        rows = [prompt_row(), *tool_rows(), text_row(REPLY), text_row(REPLY)]
        self.assertEqual('', self.stop(self.transcript(rows), final=REPLY))

    def test_earlier_turns_do_not_count(self):
        for origin in ('human', 'task-notification', None):
            with self.subTest(origin=origin):
                rows = self.multipart() + [prompt_row('next', origin), text_row('One line.'),
                                           *tool_rows(), text_row(REPLY)]
                self.assertEqual('', self.stop(self.transcript(rows), final=REPLY))

    def test_meta_and_tool_result_rows_are_not_turn_starts(self):
        meta = dict(prompt_row('[Image: original 10x10]', None), isMeta=True)
        rows = [prompt_row(), text_row(REPLY), *tool_rows(), meta, text_row('One line.'),
                *tool_rows(), text_row(REPLY)]
        self.assertIn('1 of 2 message(s)', self.stop(self.transcript(rows), final=REPLY))

    def test_three_plain_lines_midturn_continue_and_fences_do_not(self):
        three = self.transcript([prompt_row(), text_row('- a\n- b\n- c'), *tool_rows(),
                                 text_row(REPLY)])
        self.assertIn('longest 3 lines', self.stop(three))
        fenced = self.transcript([prompt_row(), text_row('Running:\n```\n1\n2\n3\n4\n```'),
                                  *tool_rows(), text_row(REPLY)])
        self.assertEqual('', self.stop(fenced))

    def test_continued_reply_is_still_measured(self):
        long_reply = '\n'.join('- line %d' % i for i in range(21))
        path = self.transcript(self.multipart())
        self.stop(path, final=long_reply, active=True)
        self.assertIn('reply length: 21 lines', self.check('UserPromptSubmit', prompt='continue'))

    def test_missing_or_garbage_transcript_is_silent(self):
        garbage = Path(self.temp.name) / 'garbage.jsonl'
        garbage.write_text('not json\n[1, 2]\n"x"\n', encoding='utf-8')
        for path in (str(garbage), str(Path(self.temp.name) / 'absent.jsonl'), ''):
            with self.subTest(path=path):
                self.assertEqual('', self.stop(path))

    def test_turn_start_found_across_chunk_boundaries(self):
        spec = importlib.util.spec_from_file_location('check_style', HOOKS / 'check-style.py')
        module = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True   # no __pycache__ beside the hooks
        spec.loader.exec_module(module)
        module.TAIL_CHUNK = 7   # splits nearly every row across reads
        rows = [text_row('old'), *self.multipart()]
        start, turn = module.current_turn(self.transcript(rows))
        self.assertEqual(rows[1]['uuid'], start['uuid'])
        self.assertEqual([r['uuid'] for r in rows[2:]], [r['uuid'] for r in turn])
        module.TAIL_CAP = 7     # no turn start within the cap -> silent
        self.assertEqual((None, []), module.current_turn(self.transcript(rows)))


    # ------------------------------------------------------------ open asks

    def module(self):
        spec = importlib.util.spec_from_file_location('check_style', HOOKS / 'check-style.py')
        module = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True   # no __pycache__ beside the hooks
        spec.loader.exec_module(module)
        return module

    def asks(self, path, raw=None):
        """Run `check-style.py asks` on a payload naming the transcript; return stdout."""
        command = ['python3', str(HOOKS / 'check-style.py'), 'asks']
        result = subprocess.run(command, input=raw if raw is not None else json.dumps(
            {'transcript_path': path}), text=True, capture_output=True, env=self.env,
            cwd=self.temp.name)
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    def event_row(self, kind='task-notification'):
        return prompt_row('<task-notification>\n<status>completed</status>\n</task-notification>',
                          kind)

    def test_asks_listed_on_event_turn(self):
        path = self.transcript([prompt_row(), text_row(REPLY), self.event_row()])
        out = self.asks(path)
        self.assertIn('OPEN ASKS (unanswered', out)
        self.assertIn('- Which one first?', out.splitlines())
        self.assertNotIn('Verdict.', out)
        # The event prompt may not be flushed to the transcript yet: same answer.
        self.assertEqual(out, self.asks(self.transcript([prompt_row(), text_row(REPLY)])))

    def test_asks_walk_through_event_turns_to_the_ask(self):
        rows = [prompt_row(), text_row(REPLY), self.event_row(), text_row('- Agent one is back.'),
                *tool_rows(), self.event_row('peer'), text_row('- Agent two is back.')]
        self.assertIn('- Which one first?', self.asks(self.transcript(rows)))

    def test_asks_silent_on_human_started_turn(self):
        rows = [prompt_row(), text_row(REPLY), prompt_row('the first one')]
        self.assertEqual('', self.asks(self.transcript(rows)))
        # A developer reply earlier in the turn chain answers every ask above it.
        rows = [prompt_row(), text_row(REPLY), prompt_row('the first one'),
                text_row('- Done.'), self.event_row()]
        self.assertEqual('', self.asks(self.transcript(rows)))

    def test_asks_silent_when_previous_reply_had_no_ask(self):
        rows = [prompt_row(), text_row('- Verdict.\n- Changed two files.'), self.event_row()]
        self.assertEqual('', self.asks(self.transcript(rows)))

    def test_newest_ask_bearing_reply_wins(self):
        rows = [prompt_row(), text_row('- Old verdict.\n- Keep the old width?'), self.event_row(),
                text_row('- New verdict.\n- Pick the new height?'), self.event_row()]
        out = self.asks(self.transcript(rows))
        self.assertIn('- Pick the new height?', out)
        self.assertNotIn('old width', out)
        # A later reply without any ask does not erase an earlier open one.
        rows += [text_row('- Agent three is back.'), self.event_row()]
        self.assertIn('- Pick the new height?', self.asks(self.transcript(rows)))

    def test_fourth_ask_is_dropped(self):
        reply = '\n'.join('- Ask number %d open?' % n for n in range(1, 5))
        out = self.asks(self.transcript([prompt_row(), text_row(reply), self.event_row()]))
        for n in (1, 2, 3):
            self.assertIn('- Ask number %d open?' % n, out)
        self.assertNotIn('Ask number 4', out)

    def test_ask_line_rules(self):
        module = self.module()
        reply = '\n'.join([
            '- Bullet ask?', '* Star ask?', '2. Numbered ask?', '3) Paren ask?',
            '- Backtick ask `1280`?`', '- Trailing spaces ask?   ', '- Statement, not an ask.',
            '- Question mid-line? then a statement.', 'Prose line ask?', '> - quoted ask?',
            '```', '- fenced ask?', '```'])
        asks = module.ask_lines(reply)
        self.assertEqual(['Bullet ask?', 'Star ask?', 'Numbered ask?'], asks)
        module.ASK_MAX = 20
        self.assertEqual(['Bullet ask?', 'Star ask?', 'Numbered ask?', 'Paren ask?',
                          'Backtick ask `1280`?`', 'Trailing spaces ask?'],
                         module.ask_lines(reply))
        long_ask = '- ' + 'word ' * 100 + '?'
        self.assertEqual(300, len(module.ask_lines(long_ask)[0]))

    def test_open_asks_ignores_sidechain_and_untagged_human_rows(self):
        module = self.module()
        side = dict(text_row('- Subagent ask?'), isSidechain=True)
        rows = [prompt_row(), text_row('- Real ask?'), self.event_row(), side]
        self.assertEqual(['Real ask?'], module.open_asks(self.transcript(rows)))
        # Rows without an origin tag: event markers in the first 400 characters decide.
        marker = prompt_row('[Subagent hand-back]\ndone', None)
        typed = prompt_row('looks fine, go ahead', None)
        self.assertEqual(['Real ask?'], module.open_asks(self.transcript(
            [prompt_row(), text_row('- Real ask?'), marker])))
        self.assertEqual([], module.open_asks(self.transcript(
            [prompt_row(), text_row('- Real ask?'), typed])))
        # A marker past the first 400 characters is not an event.
        late = prompt_row('x' * 400 + '<task-notification', None)
        self.assertEqual([], module.open_asks(self.transcript(
            [prompt_row(), text_row('- Real ask?'), late])))

    def test_open_asks_before_uuid_reads_only_older_rows(self):
        module = self.module()
        newer = text_row('- Newer ask?')
        rows = [prompt_row(), text_row('- Older ask?'), self.event_row(), newer]
        start = rows[2]
        path = self.transcript(rows)
        self.assertEqual(['Newer ask?'], module.open_asks(path))
        self.assertEqual(['Older ask?'], module.open_asks(path, before_uuid=start['uuid']))
        self.assertEqual([], module.open_asks(path, before_uuid='absent'))
        module.TAIL_CHUNK = 7   # rows split across reads still parse
        self.assertEqual(['Older ask?'], module.open_asks(path, before_uuid=start['uuid']))

    def test_asks_mode_never_fails(self):
        self.assertEqual('', self.asks('', raw=''))
        self.assertEqual('', self.asks(str(Path(self.temp.name) / 'absent.jsonl')))
        for raw in (json.dumps({'transcript_path': 7}), json.dumps({'transcript_path': None}), '{}'):
            with self.subTest(raw=raw):
                self.assertEqual('', self.asks('', raw=raw))
        for raw in ('not json', '[1, 2]'):
            with self.subTest(raw=raw):
                out = self.asks('', raw=raw)
                self.assertIn('STYLE CHECK BROKEN', out)
                self.assertEqual(1, len(out.splitlines()))

    # ------------------------------------------------------------ carry-forward net

    def carry_rows(self, kind='task-notification'):
        return [prompt_row(), text_row(REPLY), self.event_row(kind)]

    def test_stop_continues_when_final_reply_drops_the_ask(self):
        path = self.transcript(self.carry_rows())
        out = json.loads(self.stop(path, final='- Agent is back.\n- Next step?'))
        context = out['hookSpecificOutput']['additionalContext']
        self.assertIn('carry-forward: unanswered ask(s) missing from the final block: '
                      'Which one first?', context)
        self.assertIn('Consolidated answer', context)
        self.assertNotIn('before the last tool call', context)
        # Flag lost: the latch on the turn start still holds it to one.
        self.assertEqual('', self.stop(path, final='- Agent is back.'))

    def test_stop_lists_every_missing_ask(self):
        reply = '- Verdict.\n- Keep the old width?\n- Pick the new height?'
        path = self.transcript([prompt_row(), text_row(reply), self.event_row()])
        context = json.loads(self.stop(path, final='- Agent is back.'))[
            'hookSpecificOutput']['additionalContext']
        self.assertIn('missing from the final block: Keep the old width? | '
                      'Pick the new height?', context)
        # Only the dropped one is listed once the other is carried.
        path = self.transcript([prompt_row(), text_row(reply), self.event_row()])
        context = json.loads(self.stop(path, final='- Which old width should we keep?'))[
            'hookSpecificOutput']['additionalContext']
        self.assertIn('missing from the final block: Pick the new height?', context)
        self.assertNotIn('Keep the old width', context)

    def test_stop_silent_when_final_reply_carries_the_ask(self):
        path = self.transcript(self.carry_rows())
        self.assertEqual('', self.stop(path, final='- Agent is back.\n- Which one first?'))
        # Reframed with its words kept: 60% of the distinct 4+ letter words.
        rows = [prompt_row(), text_row('- Confirm the eight checkpoints 1280 and 1024 widths?'),
                self.event_row()]
        final = '- Agent is back.\n- Do these eight widths work: 1280 and 1024 checkpoints?'
        self.assertEqual('', self.stop(self.transcript(rows), final=final))

    def test_stop_hook_active_never_continues_on_dropped_ask(self):
        path = self.transcript(self.carry_rows())
        self.assertEqual('', self.stop(path, final='- Agent is back.', active=True))

    def test_stop_silent_on_human_started_turn_with_old_ask(self):
        rows = [prompt_row(), text_row(REPLY), prompt_row('the first one')]
        self.assertEqual('', self.stop(self.transcript(rows), final='- Done.'))

    def test_stands_line_does_not_carry_an_ask(self):
        rows = [prompt_row(), text_row('- Is the answer above correct?'), self.event_row()]
        stands = '- composed: the answer above stands'
        out = self.stop(self.transcript(rows), final=stands)
        self.assertIn('carry-forward: unanswered ask(s) missing', out)
        self.assertIn('Is the answer above correct?', out)

    def test_carry_finding_joins_the_midturn_finding(self):
        rows = [*self.carry_rows(), text_row(REPLY), *tool_rows(), text_row(REPLY), *tool_rows()]
        context = json.loads(self.stop(self.transcript(rows), final='- Done.'))[
            'hookSpecificOutput']['additionalContext']
        self.assertIn('mid-turn text: 2 of 2 message(s)', context)
        self.assertIn('carry-forward: unanswered ask(s) missing', context)

    def test_final_reply_falls_back_to_the_transcript(self):
        path = self.transcript(self.carry_rows() + [text_row('- Agent is back.')])
        out = self.check('Stop', transcript_path=path, stop_hook_active=False)
        self.assertIn('carry-forward: unanswered ask(s) missing', out)
        path = self.transcript(self.carry_rows() + [text_row('- Which one first?')])
        self.assertEqual('', self.check('Stop', transcript_path=path, stop_hook_active=False))

    # ------------------------------------------------------------ pulse smoke

    def pulse_with_transcript(self, prompt, path):
        return self.run_hook(['bash', str(HOOKS / 'style-pulse.sh')], prompt=prompt,
                             transcript_path=path)

    def test_pulse_event_turn_lists_the_open_asks(self):
        path = self.transcript([prompt_row(), text_row(REPLY), self.event_row()])
        text = self.pulse_with_transcript('<task-notification>\n<status>completed</status>\n'
                                          '</task-notification>', path)
        lines = text.splitlines()
        self.assertNotIn('BROKEN', text)
        self.assertIn('EVENT TURN', text)
        self.assertIn('OPEN ASKS listed after this line were never answered', text)
        self.assertIn('LENGTH (enforce)', text)
        self.assertIn('- Which one first?', lines)
        head = next(i for i, l in enumerate(lines) if l.startswith('OPEN ASKS (unanswered'))
        self.assertEqual('- Which one first?', lines[head + 1])
        self.assertGreater(head, next(i for i, l in enumerate(lines) if 'EVENT TURN' in l))

    def test_pulse_plain_turn_and_clean_event_turn_list_no_asks(self):
        path = self.transcript([prompt_row(), text_row(REPLY)])
        self.assertNotIn('OPEN ASKS (unanswered',
                         self.pulse_with_transcript('continue with the hook port', path))
        clean = self.transcript([prompt_row(), text_row('- Verdict.')])
        text = self.pulse_with_transcript('[Subagent hand-back]\ndone', clean)
        self.assertIn('EVENT TURN', text)
        self.assertNotIn('OPEN ASKS (unanswered', text)
        self.assertNotIn('BROKEN', text)
        missing = str(Path(self.temp.name) / 'absent.jsonl')
        self.assertNotIn('BROKEN', self.pulse_with_transcript('[Subagent hand-back]\ndone', missing))


    # ------------------------------------------------------------ ask children

    def test_ask_children_are_printed_indented(self):
        reply = ('- Verdict.\n- Write two rules into `agentic-workflow.md`?\n'
                 '  - rule one: carry the ask\n  * rule two: list its values\n'
                 '    plain wrapped line\n  3. numbered value\n- Next ask?')
        out = self.asks(self.transcript([prompt_row(), text_row(reply), self.event_row()]))
        self.assertEqual(['- Write two rules into `agentic-workflow.md`?',
                          '  - rule one: carry the ask', '  - rule two: list its values',
                          '  - plain wrapped line', '  - numbered value', '- Next ask?'],
                         out.splitlines()[1:])

    def test_nested_question_is_a_child_not_a_second_ask(self):
        module = self.module()
        asks = module.ask_lines('- Pick the width?\n  - which one: 1280 or 1024?\n- Pick the height?')
        self.assertEqual(['Pick the width?', 'Pick the height?'], asks)
        self.assertEqual(['which one: 1280 or 1024?'], asks[0].children)
        self.assertEqual([], asks[1].children)

    def test_ask_child_caps(self):
        module = self.module()
        many = '- Ask?\n' + ''.join('  - child %d\n' % n for n in range(1, 9))
        asks = module.ask_lines(many)
        self.assertEqual(['child %d' % n for n in range(1, 7)], asks[0].children)
        long_child = module.ask_lines('- Ask?\n  - ' + 'x' * 400)[0].children
        self.assertEqual([160], [len(c) for c in long_child])
        # 500 characters in total: a 290 character ask leaves 210 for its children.
        ask = 'a' * 289 + '?'
        asks = module.ask_lines('- %s\n' % ask + ''.join('  - %s\n' % ('c' * 200) for _ in range(3)))
        self.assertEqual(290, len(asks[0]))
        self.assertEqual([160, 50], [len(c) for c in asks[0].children])
        self.assertEqual(500, len(asks[0]) + sum(len(c) for c in asks[0].children))
        # The printed ask line itself is still cut at 300, children cut to what is left.
        asks = module.ask_lines('- %s\n  - %s' % ('a' * 400 + '?', 'c' * 300))
        self.assertEqual(300, len(asks[0]))
        self.assertEqual([160], [len(c) for c in asks[0].children])

    def test_childless_ask_is_unchanged(self):
        module = self.module()
        asks = module.ask_lines('- Pick one?\n- Statement.\n  - indented under a statement')
        self.assertEqual(['Pick one?'], asks)
        self.assertEqual([], asks[0].children)
        out = self.asks(self.transcript([prompt_row(), text_row(REPLY), self.event_row()]))
        self.assertEqual(['- Which one first?'], out.splitlines()[1:])

    def test_children_stop_at_a_blank_line_or_same_indent(self):
        module = self.module()
        asks = module.ask_lines('- Ask?\n  - kept\n\n  - after the blank line')
        self.assertEqual(['kept'], asks[0].children)
        asks = module.ask_lines('- Ask?\n  - kept\n- Sibling line\n  - not a child')
        self.assertEqual(['kept'], asks[0].children)
        fenced = module.ask_lines('- Ask?\n  - kept\n  ```\n  - in a fence\n  ```')
        self.assertEqual(['kept'], fenced[0].children)
        nested = module.ask_lines('  - Indented ask?\n    - its child\n  - sibling')
        self.assertEqual(['its child'], nested[0].children)

    def test_stop_carry_check_uses_the_ask_line_only(self):
        reply = '- Verdict.\n- Write two rules into the file?\n  - zebra giraffe antelope'
        path = self.transcript([prompt_row(), text_row(reply), self.event_row()])
        # The final reply holds the ask line's words but none of the children's: carried.
        self.assertEqual('', self.stop(path, final='- Back.\n- Write two rules into the file?'))
        path = self.transcript([prompt_row(), text_row(reply), self.event_row()])
        context = json.loads(self.stop(path, final='- Back.'))['hookSpecificOutput'][
            'additionalContext']
        self.assertIn('missing from the final block: Write two rules into the file?', context)
        self.assertNotIn('zebra', context)


if __name__ == '__main__':
    unittest.main()
