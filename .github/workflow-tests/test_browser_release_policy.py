"""Keep RC qualification exhaustive without charging every beta for the full matrix."""
import ast
import json
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def workflow(name):
    return yaml.safe_load((ROOT / ".github/workflows" / name).read_text())


class BrowserReleasePolicyTests(unittest.TestCase):
    def test_full_matrix_and_required_baseline_remain_complete(self):
        matrix = json.loads((ROOT / ".github/browser-compatibility.json").read_text())
        self.assertEqual(len(matrix), 35)
        self.assertEqual(len({row["id"] for row in matrix}), 35)
        self.assertEqual(sum(row["tier"] == "required" for row in matrix), 6)
        regression = next(row for row in matrix if row["id"] == "windows-2022-firefox-1-62-1")
        self.assertEqual(regression["tier"], "required")
        required = {(row["os"], row["engine"]) for row in matrix if row["tier"] == "required"}
        self.assertEqual(required, {("ubuntu-latest", "chromium"), ("ubuntu-latest", "firefox"),
                                   ("ubuntu-latest", "webkit"), ("windows-2022", "chromium"),
                                   ("windows-2022", "firefox"), ("macos-15-intel", "webkit")})

    def test_release_planner_event_mapping_is_explicit(self):
        source = ast.parse((ROOT / "scripts/release_versioned.py").read_text())
        resolve = next(node for node in source.body
                       if isinstance(node, ast.FunctionDef) and node.name == "_release_channel")
        actual = {}
        for node in ast.walk(resolve):
            if not (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)):
                continue
            left = node.test.left
            if not (isinstance(left, ast.Name) and left.id == "kind"):
                continue
            self.assertIsInstance(node.test.ops[0], ast.Eq)
            assignment = node.body[0]
            self.assertEqual(ast.unparse(assignment.targets[0]), "channel")
            actual[ast.literal_eval(node.test.comparators[0])] = ast.literal_eval(assignment.value)
        self.assertEqual(actual, {"schedule": "nightly", "push": "beta"})
        fallback = [node for node in ast.walk(resolve)
                    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)
                    and ast.unparse(node.value) == "inputs.get('channel')"]
        self.assertTrue(fallback, "dispatch must take the requested channel explicitly")
        prepare = next(node for node in source.body
                       if isinstance(node, ast.FunctionDef) and node.name == "prepare")
        resolved = next(node for node in ast.walk(prepare)
                        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)
                        and ast.unparse(node.value.func) == "_release_channel")
        self.assertEqual(ast.unparse(resolved.targets[0]), "channel")
        self.assertEqual([ast.unparse(argument) for argument in resolved.value.args], ["inputs", "kind"])

    def test_browser_route_remains_required_and_channel_selection_is_explicit(self):
        browser = workflow("ci.yml")["jobs"]["browser-compatibility"]
        self.assertEqual(browser["with"]["browser-extended"], "${{ github.event_name == 'schedule' || (github.event_name == 'workflow_dispatch' && (github.event.inputs.channel == '' || github.event.inputs.channel == 'rc' || github.event.inputs.channel == 'stable')) }}")
        self.assertEqual(browser["with"]["browser-release-channel"], "${{ github.event_name == 'push' && 'beta' || github.event_name == 'workflow_dispatch' && github.event.inputs.channel || '' }}")
        self.assertEqual(browser["with"]["browser-required-profile"], "windows-firefox-1.62.1")
        self.assertFalse(browser.get("continue-on-error", False))
        quality = workflow("quality-gate.yml")["jobs"]
        self.assertEqual(quality["check-0"]["uses"], "./.github/workflows/ci.yml")
        self.assertIn("check-0", quality["gate"]["needs"])


if __name__ == "__main__":
    unittest.main()
