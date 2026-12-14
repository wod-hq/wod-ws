"""Exercise the product-stage hook against throwaway hubs; the real catalogs are untouched."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = WORKSPACE_ROOT / ".claude/hooks/product-stage.py"
spec = importlib.util.spec_from_file_location("product_stage_under_test", SCRIPT)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

ROOT_CATALOG = """hubs:
  - local: workbench/hub
    repository: o/hub
entries:
  - slug: outer
    name: Outer
    repositories: []
    local: workbench/outer
    stage: Stable
  - slug: bare
    name: Bare
    repositories: [org/bare]
"""
HUB_CATALOG = """entries:
  - slug: inner
    name: Inner
    repositories: []
    local: workbench/outer/inner
    stage: Prototype
"""
EVERY_PROTOTYPE_ROOT = """hubs:
  - local: workbench/hub
    repository: o/hub
entries:
  - slug: outer
    name: Outer
    repositories: []
    local: workbench/outer
    stage: Prototype
"""
MIXED_HUB = HUB_CATALOG + """  - slug: second
    name: Second
    repositories: []
    local: workbench/second
    stage: Prototype
"""
RULE = {
    "Prototype": "prototype rule; with a semicolon",
    "Internal": "internal rule",
    "Pilot": "pilot rule",
    "Stable": "stable rule",
    "unset": "unset rule",
}
RULES_TEXT = "# rules\n\n*Last updated: 2026-12-14*\n\n> a note\n\n" + "".join("## %s\n%s\n\n" % pair for pair in RULE.items())


class ProductStageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="product-stage-tests-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        (self.root / "scripts").mkdir()
        (self.root / "scripts/gen-repo-registry.py").write_text(hook.GENERATOR.read_text())
        (self.root / "workbench/hub").mkdir(parents=True)
        (self.root / "workbench/outer/inner/src").mkdir(parents=True)
        (self.root / "workbench/org/bare").mkdir(parents=True)
        (self.root / "catalog.yml").write_text(ROOT_CATALOG)
        (self.root / "workbench/hub/catalog.yml").write_text(HUB_CATALOG)
        self.rules = self.root / "product-stage.md"
        self.rules.write_text(RULES_TEXT)
        for item in (patch.object(hook, "ROOT", self.root), patch.object(hook, "GENERATOR", self.root / "scripts/gen-repo-registry.py"),
                     patch.object(hook, "RULES", self.rules)):
            item.start()
            self.addCleanup(item.stop)

    def run_hook(self, cwd):
        with patch("sys.stdin") as stdin, patch("builtins.print") as out:
            stdin.read.return_value = '{"cwd": "%s", "hook_event_name": "UserPromptSubmit", "prompt": "go"}' % cwd
            hook.main([])
        return [call.args[0] for call in out.call_args_list]

    def run_cli(self, *args):
        with patch("sys.stdin") as stdin, patch("builtins.print") as out:
            hook.main(["--path", *map(str, args)])
        stdin.read.assert_not_called()
        return [call.args[0] for call in out.call_args_list]

    def use_catalogs(self, root_text, hub_text):
        (self.root / "catalog.yml").write_text(root_text)
        (self.root / "workbench/hub/catalog.yml").write_text(hub_text)

    def line(self, name, slug, stage, rule):
        return "PRODUCT STAGE for %s (%s): %s -- %s -> %s" % (name, slug, stage, rule, hook.DOC)

    def test_deepest_match_prints_the_rule(self):
        lines = self.run_hook(self.root / "workbench/outer/inner/src")
        self.assertEqual(lines, [self.line("Inner", "inner", "Prototype", RULE["Prototype"])])

    def test_outer_when_not_inside_inner(self):
        self.assertEqual(self.run_hook(self.root / "workbench/outer"), [self.line("Outer", "outer", "Stable", RULE["Stable"])])

    def test_missing_stage_and_derived_path(self):
        self.assertEqual(self.run_hook(self.root / "workbench/org/bare"), [self.line("Bare", "bare", "unset", RULE["unset"])])

    def test_root_summary_when_every_entry_shares_a_stage(self):
        self.use_catalogs(EVERY_PROTOTYPE_ROOT, HUB_CATALOG)
        expected = "PRODUCT STAGE for every %s product (2): Prototype -- %s -> %s" % (self.root.name, RULE["Prototype"], hook.DOC)
        self.assertEqual(self.run_hook(self.root), [expected])

    def test_root_summary_when_stages_differ(self):
        self.use_catalogs(ROOT_CATALOG, MIXED_HUB)
        expected = "PRODUCT STAGES in %s: Prototype (2) -- %s; others -- Stable: outer; unset: bare -> %s" % (
            self.root.name, RULE["Prototype"], hook.DOC)
        self.assertEqual(self.run_hook(self.root), [expected])

    def test_summary_tie_goes_to_the_earlier_stage_section(self):
        expected = "PRODUCT STAGES in %s: Prototype (1) -- %s; others -- Stable: outer; unset: bare -> %s" % (
            self.root.name, RULE["Prototype"], hook.DOC)
        self.assertEqual(self.run_hook(self.root), [expected])

    def test_unowned_folder_inside_the_workspace_gets_the_summary(self):
        self.use_catalogs(EVERY_PROTOTYPE_ROOT, HUB_CATALOG)
        (self.root / "docs").mkdir()
        for folder in (self.root / "workbench", self.root / "docs"):
            lines = self.run_hook(folder)
            self.assertEqual(len(lines), 1)
            self.assertTrue(lines[0].startswith("PRODUCT STAGE for every %s product (2): Prototype --" % self.root.name), lines)

    def test_outside_the_workspace_prints_nothing(self):
        with tempfile.TemporaryDirectory(prefix="product-stage-outside-") as outside:
            self.assertEqual(self.run_hook(outside), [])

    def test_outside_prints_nothing_even_with_unreadable_catalogs(self):
        (self.root / "workbench/hub/catalog.yml").unlink()
        with tempfile.TemporaryDirectory(prefix="product-stage-outside-") as outside:
            self.assertEqual(self.run_hook(outside), [])

    def test_session_start_payload(self):
        with patch("sys.stdin") as stdin, patch("builtins.print") as out:
            stdin.read.return_value = '{"cwd": "%s", "hook_event_name": "SessionStart", "source": "startup"}' % (self.root / "workbench/outer")
            hook.main([])
        self.assertEqual([call.args[0] for call in out.call_args_list], [self.line("Outer", "outer", "Stable", RULE["Stable"])])

    def test_path_for_a_product_file_and_folder(self):
        expected = [self.line("Inner", "inner", "Prototype", RULE["Prototype"])]
        (self.root / "workbench/outer/inner/CLAUDE.md").write_text("x")
        self.assertEqual(self.run_cli(self.root / "workbench/outer/inner/CLAUDE.md"), expected)
        self.assertEqual(self.run_cli(self.root / "workbench/outer/inner"), expected)
        self.assertEqual(self.run_cli(self.root / "workbench/outer/inner/not-created-yet.md"), expected)

    def test_path_for_the_workspace_root_and_an_unowned_folder(self):
        self.use_catalogs(EVERY_PROTOTYPE_ROOT, HUB_CATALOG)
        expected = ["PRODUCT STAGE for every %s product (2): Prototype -- %s -> %s" % (self.root.name, RULE["Prototype"], hook.DOC)]
        self.assertEqual(self.run_cli(self.root), expected)
        self.assertEqual(self.run_cli(self.root / "workbench"), expected)

    def test_path_outside_the_workspace_prints_nothing(self):
        with tempfile.TemporaryDirectory(prefix="product-stage-outside-") as outside:
            self.assertEqual(self.run_cli(outside), [])
            self.assertEqual(self.run_cli(Path(outside) / "file.md"), [])

    def test_path_without_a_value_warns(self):
        with patch("sys.stdin") as stdin, patch("builtins.print") as out:
            hook.main(["--path"])
        stdin.read.assert_not_called()
        lines = [call.args[0] for call in out.call_args_list]
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith(hook.WARNING) and "--path" in lines[0], lines)

    def test_unreadable_hub(self):
        (self.root / "workbench/hub/catalog.yml").unlink()
        lines = self.run_hook(self.root / "workbench/outer/inner")
        self.assertEqual(len(lines), 1)
        self.assertIn("warning", lines[0])

    def test_missing_rules_file(self):
        self.rules.unlink()
        for lines in (self.run_hook(self.root / "workbench/outer/inner"), self.run_hook(self.root), self.run_cli(self.root)):
            self.assertEqual(len(lines), 1)
            self.assertTrue(lines[0].startswith(hook.WARNING) and "product-stage.md" in lines[0], lines)

    def test_malformed_rules_file(self):
        for text in ("# only a title\n", RULES_TEXT.replace("## Pilot\npilot rule\n", "## Pilot\npilot rule\nsecond line\n"),
                     RULES_TEXT.replace("## Pilot\npilot rule\n", "## Pilot\n"), RULES_TEXT + "## Pilot\nagain\n"):
            self.rules.write_text(text)
            lines = self.run_hook(self.root / "workbench/outer/inner")
            self.assertEqual(len(lines), 1)
            self.assertTrue(lines[0].startswith(hook.WARNING) and "malformed" in lines[0], lines)

    def test_stage_with_no_section(self):
        self.rules.write_text(RULES_TEXT.replace("## Stable\nstable rule\n", ""))
        lines = self.run_hook(self.root / "workbench/outer")
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith(hook.WARNING) and "## Stable" in lines[0], lines)

    def test_summary_names_a_majority_stage_with_no_section(self):
        self.use_catalogs(EVERY_PROTOTYPE_ROOT, HUB_CATALOG)
        self.rules.write_text(RULES_TEXT.replace("## Prototype\n" + RULE["Prototype"] + "\n", ""))
        lines = self.run_hook(self.root)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith(hook.WARNING) and "## Prototype" in lines[0], lines)


class RealRulesTests(unittest.TestCase):
    def test_the_shipped_rules_file_holds_one_line_per_stage(self):
        table = hook.rules()
        self.assertEqual(list(table), ["Prototype", "Internal", "Pilot", "Stable", "unset"])
        self.assertTrue(table["Prototype"].startswith("confirmed-first: only what the developer named changes"))
        self.assertTrue(table["unset"].startswith("no stage recorded:"))

    def test_script_always_exits_zero(self):
        script = str(SCRIPT)
        for args in (["--path", "/"], ["--path"], ["--bogus"]):
            done = subprocess.run([sys.executable, "-B", script, *args], capture_output=True, text=True, stdin=subprocess.DEVNULL)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertLessEqual(len(done.stdout.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
