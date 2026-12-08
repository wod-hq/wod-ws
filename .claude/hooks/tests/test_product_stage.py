"""Exercise the product-stage hook against throwaway hubs; the real catalogs are untouched."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("product_stage_under_test", WORKSPACE_ROOT / ".claude/hooks/product-stage.py")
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
        for item in (patch.object(hook, "ROOT", self.root), patch.object(hook, "GENERATOR", self.root / "scripts/gen-repo-registry.py")):
            item.start()
            self.addCleanup(item.stop)

    def run_hook(self, cwd):
        with patch("sys.stdin") as stdin, patch("builtins.print") as out:
            stdin.read.return_value = '{"cwd": "%s"}' % cwd
            hook.main()
        return [call.args[0] for call in out.call_args_list]

    def test_deepest_match(self):
        lines = self.run_hook(self.root / "workbench/outer/inner/src")
        self.assertEqual(lines, ["PRODUCT STAGE for Inner (inner): Prototype -- what it allows: " + hook.DOC])

    def test_outer_when_not_inside_inner(self):
        self.assertIn("Outer (outer): Stable", self.run_hook(self.root / "workbench/outer")[0])

    def test_no_match(self):
        self.assertEqual(self.run_hook(self.root), [])
        self.assertEqual(self.run_hook(self.root / "workbench"), [])

    def test_missing_stage_and_derived_path(self):
        self.assertIn("Bare (bare): unset --", self.run_hook(self.root / "workbench/org/bare")[0])

    def test_unreadable_hub(self):
        (self.root / "workbench/hub/catalog.yml").unlink()
        lines = self.run_hook(self.root / "workbench/outer/inner")
        self.assertEqual(len(lines), 1)
        self.assertIn("warning", lines[0])


if __name__ == "__main__":
    unittest.main()
