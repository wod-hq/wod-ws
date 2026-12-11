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

    def test_nested_bullet_is_flagged_with_its_line(self):
        verdict = self.cap_verdict('- Verdict.\n- Group.\n  - Child.')
        self.assertIn('nested bullet(s) at line(s): 3 -- name the group with a ### header', verdict)

    def test_headers_with_flat_bullets_pass(self):
        reply = '- Verdict.\n\n### Hooks\n\n- One.\n- Two.\n\n### Tests\n\n- Three.'
        self.assertNotIn('STYLE CHECK', self.cap_verdict(reply))

    def test_indented_bullet_in_code_fence_passes(self):
        reply = '- Verdict.\n\n```\n- item\n  - child\n```'
        self.assertNotIn('nested bullet', self.cap_verdict(reply))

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


    # ------------------------------------------------------------ held asks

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
        self.assertIn('HELD ASKS (', out)
        self.assertIn('- Which one first…', out.splitlines())
        self.assertNotIn('Verdict.', out)
        # The event prompt may not be flushed to the transcript yet: same answer.
        self.assertEqual(out, self.asks(self.transcript([prompt_row(), text_row(REPLY)])))

    def test_asks_walk_through_event_turns_to_the_ask(self):
        rows = [prompt_row(), text_row(REPLY), self.event_row(), text_row('- Agent one is back.'),
                *tool_rows(), self.event_row('peer'), text_row('- Agent two is back.')]
        self.assertIn('- Which one first…', self.asks(self.transcript(rows)))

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

    def test_held_asks_keep_the_earliest_showing_and_count_it(self):
        module = self.module()
        rows = [prompt_row(), text_row('- Verdict.\n- Keep the old width of the sidebar?'),
                self.event_row(),
                text_row('- Back.\n- Keep the old sidebar width, now 1280 against the 1024 mock?'),
                self.event_row(), text_row('- Back.\n- Old sidebar width: keep?\n- Pick the new height?'),
                self.event_row(), text_row('- Agent three is back.')]
        held = module.held_asks(self.transcript(rows))
        self.assertEqual(['Keep the old width of the sidebar?', 'Pick the new height?'], held)
        self.assertEqual([3, 1], [ask.shows for ask in held])
        # Two bullets of one reply are two asks, however alike their words.
        twins = [prompt_row(), text_row('- Ask number 1 open?\n- Ask number 2 open?'), self.event_row()]
        self.assertEqual(2, len(module.held_asks(self.transcript(twins))))
        # A typed message clears the list; only what was shown after it is held.
        rows += [prompt_row('keep it'), text_row('- Done.\n- Ship it today?'), self.event_row()]
        self.assertEqual(['Ship it today?'], module.held_asks(self.transcript(rows)))

    def test_fourth_ask_is_dropped(self):
        reply = '\n'.join('- Ask number %d open?' % n for n in range(1, 5))
        out = self.asks(self.transcript([prompt_row(), text_row(reply), self.event_row()]))
        for n in (1, 2, 3):
            self.assertIn('- Ask number %d open…' % n, out)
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
                          'Backtick ask `1280`?`', 'Trailing spaces ask?',
                          'Question mid-line? then a statement.', 'Prose line ask?'],
                         module.ask_lines(reply))
        long_ask = '- ' + 'word ' * 100 + '?'
        self.assertEqual(300, len(module.ask_lines(long_ask)[0]))

    def test_held_asks_ignore_sidechain_and_untagged_human_rows(self):
        module = self.module()
        side = dict(text_row('- Subagent ask?'), isSidechain=True)
        rows = [prompt_row(), text_row('- Real ask?'), self.event_row(), side]
        self.assertEqual(['Real ask?'], module.held_asks(self.transcript(rows)))
        # Rows without an origin tag: event markers in the first 400 characters decide.
        marker = prompt_row('[Subagent hand-back]\ndone', None)
        typed = prompt_row('looks fine, go ahead', None)
        self.assertEqual(['Real ask?'], module.held_asks(self.transcript(
            [prompt_row(), text_row('- Real ask?'), marker])))
        self.assertEqual([], module.held_asks(self.transcript(
            [prompt_row(), text_row('- Real ask?'), typed])))
        # A marker past the first 400 characters is not an event.
        late = prompt_row('x' * 400 + '<task-notification', None)
        self.assertEqual([], module.held_asks(self.transcript(
            [prompt_row(), text_row('- Real ask?'), late])))

    def test_held_asks_before_uuid_reads_only_older_rows(self):
        module = self.module()
        newer = text_row('- Newer ask?')
        rows = [prompt_row(), text_row('- Older ask?'), self.event_row(), newer]
        start = rows[2]
        path = self.transcript(rows)
        self.assertEqual(['Older ask?', 'Newer ask?'], module.held_asks(path))
        self.assertEqual(['Older ask?'], module.held_asks(path, before_uuid=start['uuid']))
        self.assertEqual([], module.held_asks(path, before_uuid='absent'))
        module.TAIL_CHUNK = 7   # rows split across reads still parse
        self.assertEqual(['Older ask?'], module.held_asks(path, before_uuid=start['uuid']))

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

    # ------------------------------------------------------------ hold and mark

    def event_verdict(self, shown, final):
        """Stop on an event turn that follows the reply `shown`; return (stop stdout, next verdict)."""
        rows = [prompt_row(), text_row(shown), self.event_row(), text_row(final)]
        stdout = self.stop(self.transcript(rows), final=final)
        return stdout, self.check('UserPromptSubmit', prompt='continue')

    def test_ask_lines_skip_the_queue_block_counter_lines_and_quotes(self):
        module = self.module()
        reply = '\n'.join([
            '### Queue', '', '- 6 / 8 from ui · open: which width?', '- which pool first?', '',
            '---', '', '- 5 / 8 (+2) from names · open: which name?', '- > Can you confirm the date?',
            '> - Quoted block ask?', '- Which one first?'])
        self.assertEqual(['Which one first?'], module.ask_lines(reply))

    def test_ask_lines_take_a_question_closing_a_sentence_mid_line(self):
        module = self.module()
        asks = ['Should I send them with screenshots? You send them.',
                'Keep `1280`? It costs nothing.', '**Push now?** Default is no.']
        self.assertEqual(asks, module.ask_lines('\n'.join('- ' + a for a in asks)))
        none = ['Ran `a ? b : c` and it passed.', 'See https://x.test/run?id=7 for the log.',
                'The log said "why?" and stopped.', 'Renamed `isOpen?` to `open` everywhere.']
        self.assertEqual([], module.ask_lines('\n'.join('- ' + a for a in none)))

    def test_asks_print_the_first_ten_words_only(self):
        ask = '- Should I draft the three replies to the team about the release date today?'
        out = self.asks(self.transcript([prompt_row(), text_row(ask), self.event_row()]))
        self.assertEqual(['- Should I draft the three replies to the team about…'],
                         out.splitlines()[1:])

    def test_stop_never_continues_an_event_turn(self):
        # A dropped ask, then reply-shaped mid-turn text: neither continues an event turn.
        rows = [prompt_row(), text_row(REPLY), self.event_row(), text_row('- Agent is back.')]
        self.assertEqual('', self.stop(self.transcript(rows), final='- Agent is back.'))
        rows = [prompt_row(), self.event_row(), text_row(REPLY), *tool_rows(), text_row(REPLY),
                *tool_rows()]
        self.assertEqual('', self.stop(self.transcript(rows), final='- Done.'))

    def test_repeated_ask_on_an_event_turn_is_flagged_next_turn(self):
        stdout, verdict = self.event_verdict(REPLY, '- Agent is back.\n- Which one goes first?\n'
                                                    '- Waiting · 1 open above')
        self.assertEqual('', stdout)
        self.assertIn('event turn: ask re-posted (already shown 1 time(s)): Which one first…', verdict)
        self.assertNotIn('no `· {n} open above`', verdict)

    def test_missing_marker_on_an_event_turn_is_flagged_next_turn(self):
        _stdout, verdict = self.event_verdict(REPLY, '- Agent is back.')
        self.assertIn('event turn: 1 held ask(s), no `· {n} open above` at the end', verdict)
        self.assertNotIn('re-posted', verdict)
        # The marker clears it; an ask not shown before goes out in full without a finding.
        for final in ('- Agent is back · 1 open above', '- Agent is back · D1 open above',
                      '- Build failed on Linux.\n- Drop the Linux target for now? · 1 open above'):
            with self.subTest(final=final):
                self.assertNotIn('STYLE CHECK', self.event_verdict(REPLY, final)[1])
        # Nothing held, or a turn the developer opened: no finding.
        self.assertNotIn('STYLE CHECK', self.event_verdict('- Verdict.', '- Agent is back.')[1])
        rows = [prompt_row(), text_row(REPLY), prompt_row('and?'), text_row('- Which one first?')]
        self.stop(self.transcript(rows), final='- Which one first?')
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_reminder_only_untagged_row_is_an_event(self):
        module = self.module()
        notice = '<system-reminder>\nThe session you started finished.\n</system-reminder>\n'
        for content in (notice, [{'type': 'text', 'text': notice}, {'type': 'text', 'text': notice}]):
            with self.subTest(content=content):
                self.assertFalse(module.is_human_prompt(prompt_row(content, None)))
        for content in (notice + 'go ahead', [{'type': 'image'}, {'type': 'text', 'text': notice}]):
            with self.subTest(content=content):
                self.assertTrue(module.is_human_prompt(prompt_row(content, None)))
        self.assertTrue(module.is_human_prompt(prompt_row(notice, 'human')))
        rows = [prompt_row(), text_row(REPLY), prompt_row(notice, None)]
        self.assertEqual(['Which one first?'], module.held_asks(self.transcript(rows)))

    def test_every_event_marker_adds_the_event_line(self):
        markers = self.module().EVENT_MARKERS
        self.assertIn('<scheduled-task', markers)
        for marker in markers:
            with self.subTest(marker=marker):
                self.assertIn('EVENT TURN', self.prompt(marker + '\nrun the nightly check'))

    # ------------------------------------------------------------ real transcript shapes

    REMINDERS = ('<system-reminder>\n%s\n</system-reminder>\n' % ('context line ' * 40)) * 2

    def queued_row(self, prompt, kind='human'):
        return {'type': 'attachment', 'uuid': 'q%d' % next(_ids),
                'attachment': {'type': 'queued_command', 'prompt': prompt, 'commandMode': 'prompt',
                               'origin': {'kind': kind}}}

    def test_both_hooks_agree_on_reminder_wrapped_prompts(self):
        module = self.module()
        notice = '<task-notification>\n<status>completed</status>\n</task-notification>'
        shapes = {
            'reminders then marker': (self.REMINDERS + '<side-sessions-event>\ndone', True),
            'all inside a reminder': ('<system-reminder>\n%s\n</system-reminder>\n' % notice, True),
            'reminders then words': (self.REMINDERS + 'go ahead with the first one', False)}
        for name, (text, event) in shapes.items():
            with self.subTest(name=name):
                self.assertEqual(not event, module.is_human_prompt(prompt_row(text, None)))
                self.assertEqual(event, 'EVENT TURN' in self.prompt(text))
        # The event shape neither clears the held list nor gets a Stop continuation.
        rows = [prompt_row(), text_row(REPLY), prompt_row(shapes['reminders then marker'][0], None)]
        self.assertEqual(['Which one first?'], module.held_asks(self.transcript(rows)))
        rows += [text_row(REPLY), *tool_rows(), text_row('- Back.')]
        self.assertEqual('', self.stop(self.transcript(rows), final='- Back.'))

    def test_text_before_a_tool_call_is_never_held(self):
        module = self.module()
        rows = [prompt_row(), text_row('- Should the cache be flushed first?'), *tool_rows(),
                text_row('- Keep the old width?'), self.event_row()]
        self.assertEqual(['Keep the old width?'], module.held_asks(self.transcript(rows)))
        # A turn that ended on a tool call showed nothing.
        rows = [prompt_row(), text_row('- Should the cache be flushed first?'), *tool_rows(),
                self.event_row()]
        self.assertEqual([], module.held_asks(self.transcript(rows)))
        final = '- Should the cache be flushed first?'
        self.stop(self.transcript(rows + [text_row(final)]), final=final)
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_message_typed_during_an_event_turn_keeps_the_compose_check(self):
        for typed in ('also check the logs', [{'type': 'text', 'text': 'also check the logs'}]):
            with self.subTest(typed=typed):
                rows = [prompt_row(), self.event_row(), text_row(REPLY), *tool_rows(),
                        self.queued_row(typed), text_row(REPLY), *tool_rows(), text_row(REPLY)]
                self.assertIn('mid-turn text: 2 of 2', self.stop(self.transcript(rows), final=REPLY))
        rows = [prompt_row(), self.event_row(), text_row(REPLY), *tool_rows(),
                self.queued_row('[Subagent hand-back]\ndone', 'peer'), text_row(REPLY)]
        self.assertEqual('', self.stop(self.transcript(rows), final=REPLY))
        # The reply then answers the developer: asks go out again, and the old list is cleared.
        module = self.module()
        rows = [prompt_row(), text_row(REPLY), self.event_row(), *tool_rows(),
                self.queued_row('which was it?'), text_row('- Which one first?')]
        path = self.transcript(rows)
        self.stop(path, final='- Which one first?')
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))
        self.assertEqual([1], [ask.shows for ask in module.held_asks(path)])

    def test_shared_filler_words_do_not_make_two_asks_one(self):
        module = self.module()
        for a, b in [('Should I push this to main?', 'Should I delete this from main?'),
                     ('Should I push this to dev?', 'Should I push this to main?'),
                     ('Pick the width?', 'Pick the height?')]:
            with self.subTest(differ=(a, b)):
                self.assertFalse(module.same_ask(a, b))
        long_ask = 'Should I draft the three replies to the team about the release date today?'
        for a, b in [('Which one first?', 'Which one goes first?'),
                     ('Keep the old width?', 'Which old width should we keep?'),
                     ('Keep the old width of the sidebar?', 'Old sidebar width: keep?'),
                     ('Keep the old width of the sidebar?',
                      'Keep the old sidebar width, now 1280 against the 1024 mock?'),
                     ('Confirm the eight checkpoints 1280 and 1024 widths?',
                      'Do these eight widths work: 1280 and 1024 checkpoints?'),
                     (long_ask, 'Draft the 3 team replies?')]:
            with self.subTest(same=(a, b)):
                self.assertTrue(module.same_ask(a, b))
                self.assertTrue(module.same_ask(b, a))

    def test_plain_line_questions_are_asks(self):
        module = self.module()
        reply = '\n'.join(['Should I trim the over-budget comment in `X.cs`?', '**Push it now?**',
                           '- **Merge it too?**', '## Why is it slow?', '> Quoted question?',
                           '| cell? |', '```', 'fenced?', '```', 'A statement.'])
        self.assertEqual(['Should I trim the over-budget comment in `X.cs`?', '**Push it now?**',
                          '**Merge it too?**'], module.ask_lines(reply))

    def test_queue_open_text_stands_in_when_the_body_has_no_ask(self):
        module = self.module()
        queue = ('### Queue\n\n- 6 / 8 from ui · 2 open · open: which breakpoint owns the overflow?\n'
                 '- 2 / 3 from names\n\n---\n\n- Verdict.')
        self.assertEqual(['which breakpoint owns the overflow?'], module.ask_lines(queue))
        self.assertEqual(['Ship it today?'], module.ask_lines(queue + '\n- Ship it today?'))
        self.assertEqual(['the sidebar width'],
                         module.ask_lines('- 1 / 2 from ui · open: the sidebar width'))
        self.assertEqual([], module.ask_lines('- 1 / 2 from ui\n- Verdict.'))
        # `open:` saying that nothing is open names no question.
        for text in ('none', 'none for you yet; flags are being built', 'Nothing until the run lands', '—'):
            with self.subTest(text=text):
                self.assertEqual([], module.ask_lines('- 1 / 2 from ui · open: %s' % text))

    # ------------------------------------------------------------ pulse smoke

    def pulse_with_transcript(self, prompt, path):
        return self.run_hook(['bash', str(HOOKS / 'style-pulse.sh')], prompt=prompt,
                             transcript_path=path)

    def test_pulse_event_turn_lists_the_held_asks(self):
        path = self.transcript([prompt_row(), text_row(REPLY), self.event_row()])
        text = self.pulse_with_transcript('<task-notification>\n<status>completed</status>\n'
                                          '</task-notification>', path)
        lines = text.splitlines()
        self.assertNotIn('BROKEN', text)
        self.assertIn('EVENT TURN', text)
        self.assertIn('Never repeat an ask shown since', text)
        self.assertIn('LENGTH (enforce)', text)
        self.assertIn('- Which one first…', lines)
        head = next(i for i, l in enumerate(lines) if l.startswith('HELD ASKS ('))
        self.assertEqual('- Which one first…', lines[head + 1])
        self.assertGreater(head, next(i for i, l in enumerate(lines) if 'EVENT TURN' in l))

    def test_pulse_plain_turn_and_clean_event_turn_list_no_asks(self):
        path = self.transcript([prompt_row(), text_row(REPLY)])
        self.assertNotIn('HELD ASKS (',
                         self.pulse_with_transcript('continue with the hook port', path))
        clean = self.transcript([prompt_row(), text_row('- Verdict.')])
        text = self.pulse_with_transcript('[Subagent hand-back]\ndone', clean)
        self.assertIn('EVENT TURN', text)
        self.assertNotIn('HELD ASKS (', text)
        self.assertNotIn('BROKEN', text)
        missing = str(Path(self.temp.name) / 'absent.jsonl')
        self.assertNotIn('BROKEN', self.pulse_with_transcript('[Subagent hand-back]\ndone', missing))


    # ------------------------------------------------------------ ask children

    def test_ask_children_are_not_printed(self):
        reply = ('- Verdict.\n- Write two rules into `agentic-workflow.md`?\n'
                 '  - rule one: carry the ask\n  * rule two: list its values\n'
                 '    plain wrapped line\n  3. numbered value\n- Next ask?')
        out = self.asks(self.transcript([prompt_row(), text_row(reply), self.event_row()]))
        self.assertEqual(['- Write two rules into `agentic-workflow.md`…', '- Next ask…'],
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
        self.assertEqual(['- Which one first…'], out.splitlines()[1:])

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

    # ------------------------------------------------------------ compact sizing

    QUESTION = 'does the build still pass on main after the merge'   # 10 words, no depth cue
    FLAG = 'compact: the question ran %d words and asked for no depth; the reply ran %d lines -- default 1-3'

    def lines(self, count):
        return '\n'.join('- line %d' % n for n in range(count))

    def compact(self, question, reply, rows=None, origin='human'):
        """Stop on a transcript whose turn starts with `question`; return (stop stdout, next verdict)."""
        rows = rows if rows is not None else [prompt_row(question, origin), text_row(reply)]
        stdout = self.check('Stop', transcript_path=self.transcript(rows), last_assistant_message=reply)
        return stdout, self.check('UserPromptSubmit', prompt='continue')

    def test_pulse_opens_with_the_size_line(self):
        text = self.prompt('continue')
        body = [l for l in text.splitlines() if l.strip() and not l.startswith('#')]
        self.assertTrue(body[0].startswith('SIZE (enforce): Read the room: super compact by default'))
        self.assertIn('A deep answer aims for 15 lines or fewer, hard cap 20;', text)
        self.assertNotIn('BROKEN', text)

    def test_short_question_with_long_reply_is_flagged_as_advisory(self):
        stdout, verdict = self.compact(self.QUESTION, self.lines(8))
        self.assertIn(self.FLAG % (10, 8), verdict)
        self.assertIn('STYLE CHECK', verdict)
        # Advisory: the Stop run prints nothing, so it neither blocks nor continues the turn.
        self.assertEqual('', stdout)

    def test_compact_goes_beside_the_cap_findings(self):
        reply = 'Prose line.\n' + '\n'.join('- ' + ' '.join(['word'] * 16) for _ in range(7))
        _stdout, verdict = self.compact(self.QUESTION, reply)
        self.assertIn('bullet cap 15 words', verdict)
        self.assertIn(self.FLAG % (10, 8), verdict)

    def test_every_depth_cue_clears_the_flag(self):
        cues = ('-how', '-leaves', '-dump', '-plan', '-compose', 'explain', 'analy', 'expand',
                'deep', 'walk me through', 'go over', 'all of it', 'full list', 'in detail', 'why')
        for cue in cues:
            with self.subTest(cue=cue):
                _stdout, verdict = self.compact('does the build pass on main %s please' % cue.upper(),
                                                self.lines(8))
                self.assertNotIn('compact:', verdict)
        _stdout, verdict = self.compact('explain how the build still passes on main after merge',
                                        self.lines(8))
        self.assertNotIn('compact:', verdict)

    def test_long_question_is_not_flagged(self):
        thirty = ' '.join(['word'] * 30)
        self.assertNotIn('compact:', self.compact(thirty, self.lines(8))[1])
        # The edge: 25 words are still short, 26 are not.
        self.assertIn(self.FLAG % (25, 8), self.compact(' '.join(['word'] * 25), self.lines(8))[1])
        self.assertNotIn('compact:', self.compact(' '.join(['word'] * 26), self.lines(8))[1])

    def test_short_reply_is_not_flagged(self):
        for count in (1, 4, 5):
            with self.subTest(count=count):
                self.assertNotIn('compact:', self.compact(self.QUESTION, self.lines(count))[1])
        self.assertIn(self.FLAG % (10, 6), self.compact(self.QUESTION, self.lines(6))[1])

    def test_reply_lines_are_counted_like_the_line_cap(self):
        # Fenced lines, table rows, `---` rules and blank lines are not readable lines.
        reply = ('- One.\n- Two.\n\n---\n\n```\na\nb\nc\n```\n| h | h |\n| - | - |\n| 1 | 2 |\n'
                 '- Three.\n- Four.\n- Five.')
        self.assertNotIn('compact:', self.compact(self.QUESTION, reply)[1])
        self.assertIn(self.FLAG % (10, 6), self.compact(self.QUESTION, reply + '\n- Six.')[1])

    def test_only_the_developers_own_words_count(self):
        pasted = '<pasted_content id="a">\n%s\n</pasted_content id="a">' % ' '.join(['word'] * 200)
        question = 'fix the typo in this line please ' + pasted
        self.assertIn(self.FLAG % (7, 8), self.compact(question, self.lines(8))[1])
        # A depth cue inside the pasted block is not the developer asking for depth.
        cued = '<pasted_content id="b">\nexplain why, analyze in detail -how\n</pasted_content id="b">'
        self.assertIn(self.FLAG % (7, 8), self.compact('fix the typo in this line please ' + cued,
                                                       self.lines(8))[1])
        # The same goes for reminders the app adds to the prompt.
        reminder = '<system-reminder>\n%s\n</system-reminder>\n' % ' '.join(['word'] * 90)
        self.assertIn(self.FLAG % (10, 8), self.compact(reminder + self.QUESTION, self.lines(8))[1])
        # The developer's own words past 25 clear it, whatever surrounds them.
        own = ' '.join(['word'] * 30)
        self.assertNotIn('compact:', self.compact(pasted + ' ' + own, self.lines(8))[1])

    def test_event_turn_is_skipped(self):
        for origin in ('task-notification', 'peer'):
            with self.subTest(origin=origin):
                _stdout, verdict = self.compact('', self.lines(8), rows=[
                    prompt_row('<task-notification>\n<status>completed</status>\n</task-notification>',
                               origin), text_row(self.lines(8))])
                self.assertNotIn('compact:', verdict)
        untagged = prompt_row('[Subagent hand-back]\ndone: 4 files changed', None)
        self.assertNotIn('compact:', self.compact('', self.lines(8), rows=[untagged, text_row(self.lines(8))])[1])
        # An event turn after a human one is judged by the event, not the earlier question.
        rows = [prompt_row(self.QUESTION), text_row('- Done.'), self.event_row(), text_row(self.lines(8))]
        self.assertNotIn('compact:', self.compact('', self.lines(8), rows=rows)[1])

    def test_question_is_the_last_real_user_row(self):
        meta = dict(prompt_row('[Image: original 10x10]', None), isMeta=True)
        reply = self.lines(8)
        rows = [prompt_row(' '.join(['word'] * 30)), text_row('- Old.'), prompt_row(self.QUESTION),
                meta, text_row('- Checking.'), *tool_rows(), text_row(reply)]
        self.assertIn(self.FLAG % (10, 8), self.compact('', reply, rows=rows)[1])
        # The latest prompt decides: an earlier short one does not.
        rows = [prompt_row(self.QUESTION), text_row('- Old.'), prompt_row(' '.join(['word'] * 30)),
                *tool_rows(), text_row(reply)]
        self.assertNotIn('compact:', self.compact('', reply, rows=rows)[1])

    def test_unfindable_question_is_skipped_silently(self):
        reply = self.lines(8)
        # No transcript, an absent one, garbage, a transcript with no user row, an empty prompt,
        # a prompt of only pasted text, a slash-command row.
        self.assertEqual('', self.check('Stop', last_assistant_message=reply))
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))
        self.assertEqual('', self.check('Stop', transcript_path=str(Path(self.temp.name) / 'absent.jsonl'),
                                        last_assistant_message=reply))
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))
        cases =[[text_row(reply)], [prompt_row(''), text_row(reply)],
                 [prompt_row('<pasted_content id="a">\nsome words\n</pasted_content id="a">'), text_row(reply)],
                 [prompt_row('<command-name>/model</command-name>', None), text_row(reply)]]
        for rows in cases:
            with self.subTest(rows=rows[0]):
                stdout, verdict = self.compact('', reply, rows=rows)
                self.assertEqual('', stdout)
                self.assertNotIn('STYLE CHECK', verdict)
        garbage = Path(self.temp.name) / 'garbage.jsonl'
        garbage.write_text('not json\n[1, 2]\n"x"\n', encoding='utf-8')
        self.check('Stop', transcript_path=str(garbage), last_assistant_message=reply)
        self.assertNotIn('STYLE CHECK', self.check('UserPromptSubmit', prompt='continue'))

    def test_walkthrough_turn_is_exempt(self):
        # The markers are per-workspace config, so the test brings its own.
        module = self.module()
        reply = '- [walkthrough] #1: missing row\n' + self.lines(8)
        ask = lambda: 'match'   # noqa: E731
        marked = {'walkthrough-markers': [r'\[walkthrough\]']}
        self.assertEqual([], [f for f in module.measure(reply, marked, ask) if f.startswith('compact:')])
        self.assertEqual([self.FLAG % (1, 9)],
                         [f for f in module.measure(reply, {}, ask) if f.startswith('compact:')])
        self.assertEqual([], module.measure(reply, {}, None))


if __name__ == '__main__':
    unittest.main()
