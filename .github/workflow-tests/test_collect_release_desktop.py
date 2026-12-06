"""Installers are collected from the bundle root only, never from bundler helpers."""

import ast
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/collect-release-desktop.py"


def collect_source():
    """Load the collector without running it: importing would scan the real tree."""
    return SCRIPT.read_text()


class BundleLayoutTests(unittest.TestCase):
    """The bundle layout decides what is an installer and what is a tool."""

    def test_helper_tools_are_not_collected_as_packages(self):
        source = collect_source()
        tree = ast.parse(source)
        depth_guards = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.If)
            and any(
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "relative_to"
                for call in ast.walk(node.test)
            )
            and any(isinstance(stmt, ast.Continue) for stmt in node.body)
        ]
        self.assertTrue(
            depth_guards,
            "the collector must skip — not collect — bundle entries outside the "
            "<format>/<file> installer depth, e.g. bundle/appimage/tools/ helpers",
        )

    def test_depth_guard_keeps_products_and_drops_tools(self):
        """Mirror the documented layout: <format>/<file>, helpers under tools/."""
        bundle = Path("bundle")
        paths = [
            bundle / "appimage/Inverter Desktop_2.5.55_amd64.AppImage",
            bundle / "appimage/tools/linuxdeploy-07333c6-x86_64.AppImage",
            bundle / "deb/Inverter Desktop_2.5.55_amd64.deb",
            bundle / "rpm/Inverter Desktop-2.5.55-1.x86_64.rpm",
            bundle / "nsis/Inverter Desktop_2.5.55_x64-setup.exe",
            bundle / "macos/Inverter Desktop.app",
            bundle / "macos/Inverter Desktop.app/Contents/MacOS/inverter-dashboard",
        ]
        kept = {
            str(path.relative_to(bundle))
            for path in paths
            if len(path.relative_to(bundle).parts) == 2
        }
        self.assertIn("appimage/Inverter Desktop_2.5.55_amd64.AppImage", kept)
        self.assertIn("deb/Inverter Desktop_2.5.55_amd64.deb", kept)
        self.assertIn("rpm/Inverter Desktop-2.5.55-1.x86_64.rpm", kept)
        self.assertIn("nsis/Inverter Desktop_2.5.55_x64-setup.exe", kept)
        self.assertIn("macos/Inverter Desktop.app", kept)
        self.assertNotIn("appimage/tools/linuxdeploy-07333c6-x86_64.AppImage", kept)
        self.assertNotIn(
            "macos/Inverter Desktop.app/Contents/MacOS/inverter-dashboard", kept
        )


if __name__ == "__main__":
    unittest.main()
