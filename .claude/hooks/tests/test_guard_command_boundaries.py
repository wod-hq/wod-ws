"""Synthetic hook checks; command strings never execute as Git or build commands."""
import json
from pathlib import Path
import subprocess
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
            "cat <<'EOF'\nGIT_INDEX_FILE=/tmp/i git commit -m x\nEOF",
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
