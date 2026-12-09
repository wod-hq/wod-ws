"""Synthetic hook checks; command strings never execute as Git or build commands."""
import json
from pathlib import Path
import subprocess
import time
import unittest

from test_commit_switch import SwitchHarness


GUARD = Path(__file__).resolve().parents[1] / "guard-git.py"


class CommandBoundaryTests(unittest.TestCase):
    def verdict(self, command):
        return subprocess.run(
            ["python3", str(GUARD)],
            input=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}),
            text=True, capture_output=True,
        ).returncode

    def test_read_only_config_commands_remain_independent(self):
        for separator in [";", "&&", "||", "|"]:
            command = f"git config --get commit.gpgsign {separator} git config --get gpg.program"
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 0)

    def test_development_commands_are_not_locally_gated(self):
        for command in ["pnpm build", "pnpm test", "pnpm dev", "npm install",
                        "pnpm exec playwright test", "dotnet build", "dotnet test"]:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 0)

    def test_each_chained_write_retains_its_policy(self):
        for command in ["git status; git push", "git push; git status",
                        "git config --get user.name && git config user.name changed",
                        "git add -- file; git reset --hard", "git status || git clean -fd"]:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 2)

    REPO = str(GUARD.parents[2])
    WRITES = ["git reset --hard", "git push --force origin main", f"git -C {REPO} reset --hard"]

    def test_a_newline_separates_commands_like_a_semicolon(self):
        for write in self.WRITES:
            for command in [f"ls\n{write}", f"{write}\nls", f"echo hi\n\n{write}", f"ls\r\n{write}\r\n",
                            f"ls &&\n{write}", f"ls;\n{write}", f"(\n{write}\n)", f"cd sub\n{write}"]:
                with self.subTest(command=command):
                    self.assertEqual(self.verdict(command), 2)

    def test_a_directory_change_still_hides_the_repository_on_a_later_line(self):
        self.assertEqual(self.verdict("cd sub\ngit status"), 0)
        self.assertEqual(self.verdict("cd sub\ngit reset --hard"), 2)

    def test_a_line_continuation_is_not_a_separator(self):
        self.assertEqual(self.verdict("ls \\\n -la"), 0)
        self.assertEqual(self.verdict("ls \\\r\n -la"), 0)
        for command in ["git \\\n reset --hard", f"git -C {self.REPO} \\\n  reset --hard",
                        "git push \\\n --force origin main", "gi\\\nt reset --hard"]:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 2)

    def test_multi_line_reads_stay_allowed(self):
        for command in ["ls\ngit status", "git status\n", "ls\r\ngit log --oneline\r\n", "git status\n\n\ngit diff",
                        'git log --format="a\nb"']:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 0)

    def test_a_quoted_newline_keeps_the_verdict_of_one_line(self):
        for multi, single in [('git commit -m "line1\nline2"', 'git commit -m "line1 line2"'),
                              ("git commit -m 'line1\nline2'", "git commit -m 'line1 line2'"),
                              ('git tag -a v1 -m "a\nb"', 'git tag -a v1 -m "a b"')]:
            with self.subTest(command=multi):
                self.assertEqual(self.verdict(multi), self.verdict(single))

    def test_an_unbalanced_quote_still_splits_on_newlines(self):
        for command in ["echo 'x\ngit reset --hard", "# don't\ngit reset --hard"]:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 2)

    def test_the_body_of_a_quoted_heredoc_is_scanned_like_any_line(self):
        # Fail-safe: the guard cannot tell a heredoc body from code, so a quoted body that holds a git command
        # is refused too (an accepted over-refusal); a body without one keeps its verdict.
        for opener in ["cat <<'EOF' > f", 'cat <<"EOF" > f', "cat <<\\EOF > f", "cat <<-'EOF' > f", "cat > f <<'EOF'"]:
            for write in self.WRITES:
                with self.subTest(opener=opener, write=write):
                    body = f"{opener}\nnote\n{write}\nEOF"
                    self.assertEqual(self.verdict(body), 2)
                    self.assertEqual(self.verdict(body + "\nls"), 2)
                    self.assertEqual(self.verdict(body + f"\n{write}"), 2)
        self.assertEqual(self.verdict("cat <<-'EOF' > f\n\tgit reset --hard\n\tEOF\nls"), 2)
        self.assertEqual(self.verdict("x=$(cat <<'EOF'\ngit reset --hard\nEOF\n)\nls"), 2)
        self.assertEqual(self.verdict("cat <<'EOF' > f\nnote\nEOF\nls"), 0)

    def test_a_commit_message_heredoc_keeps_the_verdict_of_a_plain_message(self):
        for message in ["fix: a thing", "fix: don't break it\n\nsecond line"]:
            with self.subTest(message=message):
                heredoc = f"git commit -m \"$(cat <<'EOF'\n{message}\nEOF\n)\""
                self.assertEqual(self.verdict(heredoc), self.verdict("git commit -m msg"))

    def test_a_delimiter_with_text_after_its_quote_hides_nothing(self):
        self.assertEqual(self.verdict("cat <<'E'F\nEF\ngit reset --hard\nE"), 2)

    def test_a_heredoc_marker_in_a_default_value_hides_nothing(self):
        self.assertEqual(self.verdict("echo ${x:-<<'EOF'}\ngit reset --hard\nEOF"), 2)

    def test_a_heredoc_marker_in_a_substitution_pattern_hides_nothing(self):
        self.assertEqual(self.verdict("echo ${x/<<'EOF'/}\ngit reset --hard\nEOF"), 2)

    def test_a_shift_in_an_arithmetic_command_hides_nothing(self):
        self.assertEqual(self.verdict("(( x=1<<'2' ))\ngit reset --hard\n2"), 2)

    def test_a_shift_in_an_arithmetic_expansion_hides_nothing(self):
        self.assertEqual(self.verdict('echo $((1<<"2"))\ngit reset --hard\n2'), 2)

    def test_a_heredoc_marker_in_an_array_assignment_hides_nothing(self):
        self.assertEqual(self.verdict("a=(<<'EOF')\ngit reset --hard\nEOF"), 2)

    def test_an_unquoted_heredoc_body_is_still_scanned(self):
        for write in self.WRITES:
            for command in [f"cat <<EOF > f\n{write}\nEOF", f"cat <<-EOF > f\n{write}\nEOF\nls",
                            f"cat <<EOF\ndon't\nEOF\n{write}\necho can't",
                            f"cat <<'EOF'\n{write}", f"cat <<'EOF'\nnote\nEOF2\n{write}",
                            f"# a heredoc <<'EOF' in a comment\n{write}\ncat <<'EOF' > f\nbody\nEOF"]:
                with self.subTest(command=command):
                    self.assertEqual(self.verdict(command), 2)
        self.assertEqual(self.verdict("cat <<EOF > f\nnote\nEOF\nls"), 0)


    # Parser hardening (developer-approved 2026-12-09): every payload is only fed to the guard, never run.
    def assertBlocked(self, commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 2)

    def assertAllowed(self, commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(self.verdict(command), 0)

    def test_item01_fused_operator_runs_split_into_separators(self):
        self.assertBlocked([
            "ls &\\\n; git reset --hard", "ls ;\\\n; git reset --hard", "ls |\\\n; git reset --hard",
            "ls &&\\\n; git reset --hard", "ls |&\\\n; git reset --hard", "ls (\\\n; git reset --hard",
            ";\\\n;git reset --hard", "ls &; git reset --hard", "ls |; git reset --hard",
            "ls &&; git reset --hard", "ls (; git reset --hard", "ls |& git reset --hard",
            "ls ;; git reset --hard", "ls ;& git reset --hard", "ls;;git reset --hard"])

    def test_item02_a_redirection_before_the_command_keeps_the_command_ahead(self):
        self.assertBlocked([
            ">/dev/null git reset --hard", "2>&1 git reset --hard", "<in git reset --hard",
            ">>log 2>&1 git reset --hard", "FOO=1 >out git reset --hard", "ls; >/dev/null git reset --hard",
            "&>/dev/null git reset --hard", "<<x git reset --hard\nx", "git >/dev/null reset --hard",
            "git 2>&1 reset --hard", "> out git reset --hard"])
        self.assertAllowed(["git status > out.txt", ">/dev/null git status", "2>&1 git log", "ls >out; git diff"])

    def test_item03_compound_keywords_open_a_command(self):
        self.assertBlocked([
            "if git reset --hard; then ls; fi", "while git reset --hard; do ls; done",
            "until git reset --hard; do ls; done", "if ! git reset --hard; then ls; fi",
            "ls; if git reset --hard\nthen ls\nfi"])
        self.assertAllowed(["if [ -f x ]; then ls; fi", "while read l; do echo $l; done", "if git diff --quiet; then ls; fi"])

    def test_item04_a_variable_holding_git_runs_git(self):
        self.assertBlocked([
            "g=git; $g reset --hard", "g=/usr/bin/git; ${g} reset --hard", 'g="git"; "$g" reset --hard',
            "export g=git; $g reset --hard", "g=git\n$g reset --hard", "g=git && $g reset --hard",
            "g=git; ls; ${g} reset --hard"])
        self.assertAllowed(["$g reset --hard", "x=1; echo $x", "g=ls; $g -la", "g=git; echo $g"])

    def test_item05_interpreters_and_eval_run_their_string(self):
        self.assertBlocked([
            'bash -c "git reset --hard"', "sh -c 'git reset --hard'", 'zsh -lc "ls; git reset --hard"',
            'eval "git reset --hard"', "eval git reset --hard", "dash -c 'git reset --hard'",
            "ksh -c 'git reset --hard'", 'bash -o pipefail -c "git reset --hard"', 'sudo bash -c "git reset --hard"',
            "/bin/sh -c 'git reset --hard'", "bash -c \"bash -c 'git reset --hard'\"",
            'bash -lc "git reset --hard" >/dev/null', 'eval "ls; git reset --hard"', "ls; eval git reset --hard",
            "env X=1 sh -c 'git reset --hard'", "eval eval eval git reset --hard", "eval " * 30 + "git reset --hard"])
        self.assertAllowed(['bash -c "ls"', 'eval "echo hi"', "bash script.sh", "bash -c 'git status'",
                            'sh -c "echo git reset"', "eval git status"])

    def test_item06_command_and_process_substitutions_are_parsed(self):
        self.assertBlocked([
            'echo "$(ls\ngit reset --hard)"', "echo `ls\ngit reset --hard`", "echo $(git reset --hard)",
            "cat <(git reset --hard)", "ls >(git reset --hard)", 'echo "$(echo "$(git reset --hard)")"',
            'echo "`git reset --hard`"', 'echo "$(ls; git reset --hard)"', 'x="$(git reset --hard)"',
            'echo "$(echo ")"; git reset --hard)"'])
        self.assertAllowed(["echo $(date)", 'echo "$(date)"', "echo '$(git reset --hard)'", "echo `date`"])

    def test_item07_a_trailing_backslash_is_nothing(self):
        self.assertBlocked(["git reset --hard\\", "ls; git reset --hard\\", "git reset --hard \\"])

    def test_item08_an_unbalanced_quote_still_drops_quotes_and_splits(self):
        self.assertBlocked(["cat <<EOF\ndon't\nEOF\ng''it reset --hard", '"git" reset --hard # don\'t',
                            "git re'set' --hard # don't", "echo don't; g\"\"it reset --hard",
                            "cat <<EOF\ndon't\nEOF\n\"git\" reset --hard"])

    def test_item09_a_backslash_before_a_carriage_return_is_not_a_continuation(self):
        self.assertBlocked(["echo a\\\r\ngit reset --hard", "echo a\\\r\n\r\ngit reset --hard", "ls \\\r\ngit reset --hard"])
        self.assertAllowed(["ls \\\n -la", "ls \\\r\n -la"])

    def test_item10_a_continuation_inside_double_quotes_is_removed(self):
        self.assertBlocked(['"gi\\\nt" reset --hard', 'git "re\\\nset" --hard', 'git reset "--ha\\\nrd"',
                            'gi"\\\n"t reset --hard'])
        self.assertAllowed(['git log "--format=a\\\nb"', "echo 'a\\\nb'"])

    def test_item11_quote_pairing_across_heredoc_prose_hides_no_line(self):
        for quote in ["'", '"']:
            self.assertBlocked([f"cat <<A\n{quote}tis\nA\ngit reset --hard\ncat <<B\n{quote}twas\nB",
                                f"cat <<'A'\nx {quote}y\nA\ngit reset --hard\ncat <<B\nz {quote}w\nB"])
            self.assertAllowed([f"cat <<A\n{quote}tis\nA\ngit status\ncat <<B\n{quote}twas\nB"])
        self.assertBlocked(["cat <<EOF\ndon't\nEOF\necho 'a.'\ngit reset --hard\necho 'b.'\ncat <<EOF\ncan't\nEOF"])
        self.assertAllowed(["cat <<EOF\ndon't\nEOF\necho 'a.'\ngit status\necho 'b.'\ncat <<EOF\ncan't\nEOF"])

    def test_deeply_nested_input_is_read_in_bounded_time(self):
        started = time.time()
        for command in ["$(" * 3000 + ")" * 3000, "eval " * 3000 + "ls", '"$(' * 500 + "ls" + ')"' * 500]:
            self.assertEqual(self.verdict(command), 0)
        self.assertLess(time.time() - started, 30)

    def test_a_quoted_line_that_reads_like_a_git_call_is_refused(self):
        # Accepted over-refusal (developer, 2026-12-09): every physical line is also scanned as its own command string.
        self.assertBlocked(['echo "ls\ngit reset --hard"', "echo 'ls\ngit reset --hard'"])

    def test_ordinary_commands_keep_their_verdict_after_the_hardening(self):
        self.assertAllowed(["ls\ngit status", "git status > out.txt", 'bash -c "ls"', 'eval "echo hi"', "echo $(date)",
                            "x=1; echo $x", "if [ -f x ]; then ls; fi", "git log --oneline | head", "gh pr view 1",
                            "git status; git log -3", "ls &\ngit diff"])
        self.assertEqual(self.verdict("git commit -m \"$(cat <<'EOF'\nmsg\nEOF\n)\""), self.verdict("git commit -m msg"))


class TemporaryIndexTests(SwitchHarness):
    """A commit-creating call with `GIT_INDEX_FILE` set never runs, the repository's commit flag being ON."""

    def setUp(self):
        super().setUp()
        self.say("~commit_on workbench/product")
        self.assertEqual(0, self.guard(self.commit).returncode)

    def refused(self, command):
        result = self.guard(command)
        return result.returncode == 2 and "temporary index" in result.stderr

    def test_a_commit_through_a_temporary_index_is_refused(self):
        commands = [
            "GIT_INDEX_FILE=/tmp/i " + self.commit,
            'GIT_INDEX_FILE=/tmp/i git -C . commit -m "x"',
            "env GIT_INDEX_FILE=/tmp/i git commit -m x",
            "env -i PATH=/usr/bin GIT_INDEX_FILE=/tmp/i /usr/bin/git commit -m x",
            "export GIT_INDEX_FILE=/tmp/i; git commit -m x",
            "export GIT_INDEX_FILE=/tmp/i\ngit add -- a\ngit commit -m x",
            "GIT_INDEX_FILE=/tmp/i && git commit -m x",
            "GIT_INDEX_FILE=$(mktemp -u)/i git commit -m x",
            "export GIT_INDEX_FILE=`mktemp`; git commit -m x",
            "GIT_INDEX_FILE=/tmp/git git commit -m x",
            "# don't touch the real index\nGIT_INDEX_FILE=/tmp/i \\\n  git commit -m x",
            'export GIT_INDEX_FILE=/tmp/i; c="$(git commit-tree HEAD -m x)"',
            # a heredoc body is scanned like any line, so a quoted one cannot hide the commit (2026-12-09)
            "cat <<'EOF'\nGIT_INDEX_FILE=/tmp/i git commit -m x\nEOF",
            "cat <<'EOF' > f\nnote\nEOF\nGIT_INDEX_FILE=/tmp/i git commit -m x",
            "cat <<'EOF'\nnote\nGIT_INDEX_FILE=/tmp/i git commit -m x\nEOF\nls",
        ] + ["GIT_INDEX_FILE=/tmp/i git {} x".format(sub)
             for sub in ("merge", "rebase", "cherry-pick", "revert", "am", "commit-tree")]
        for command in commands:
            with self.subTest(command=command):
                self.assertTrue(self.refused(command))
        self.assertIn("restore --staged -- <path>", self.guard(commands[0]).stderr)

    def test_other_calls_keep_their_verdict(self):
        for command in [
            "GIT_INDEX_FILE=/tmp/i git diff --cached",
            "export GIT_INDEX_FILE=/tmp/i; git status; git diff",
            "echo 'GIT_INDEX_FILE=/tmp/i git commit'",
            self.commit.replace("added a thing", "refused GIT_INDEX_FILE=x"),
        ]:
            with self.subTest(command=command):
                self.assertEqual(0, self.guard(command).returncode)
        for command in [  # blocked as a chained commit, not by the temporary-index rule
            "GIT_INDEX_FILE=/tmp/i git diff; git commit -m x",
            "(export GIT_INDEX_FILE=/tmp/i; git status); git commit -m x",
            "export GIT_INDEX_FILE=/tmp/i; git status; unset GIT_INDEX_FILE; git commit -m x",
        ]:
            with self.subTest(command=command):
                self.assertFalse(self.refused(command))


if __name__ == "__main__":
    unittest.main()
