"""Keep pull-request macOS jobs on Intel and within the account's capacity."""

import json
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def workflow(name):
    return yaml.safe_load((ROOT / ".github/workflows" / name).read_text())


class MacosRunnerPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ci = workflow("ci.yml")
        cls.mobile = workflow("mobile.yml")
        cls.quality = workflow("quality-gate.yml")
        cls.browser_matrix = json.loads(
            (ROOT / ".github/browser-compatibility.json").read_text()
        )

    def required_macos_browser_targets(self):
        return [
            (row["id"], row["os"], row["engine"])
            for row in self.browser_matrix
            if row.get("tier") == "required"
            and str(row.get("os", "")).startswith("macos")
        ]

    def test_required_webkit_and_ios_use_pinned_intel_runners(self):
        self.assertEqual(
            self.required_macos_browser_targets(),
            [("macos-15-intel-webkit-1-64-0", "macos-15-intel", "webkit")],
        )
        self.assertEqual(self.mobile["jobs"]["ios"]["runs-on"], "macos-26-intel")

    def test_every_macos_browser_target_uses_the_intel_runner(self):
        rows = [
            row
            for row in self.browser_matrix
            if str(row.get("os", "")).startswith("macos")
        ]
        self.assertEqual(len(rows), 11)
        self.assertEqual({row["os"] for row in rows}, {"macos-15-intel"})
        for row in rows:
            self.assertTrue(row["id"].startswith("macos-15-intel-"), row["id"])

    def test_schedule_and_rc_macos_jobs_share_a_run_scoped_queue(self):
        condition = (
            "(github.event_name == 'schedule' || github.event_name == "
            "'workflow_dispatch')"
        )
        jobs = (
            (self.ci["jobs"]["browser-compatibility"], "macos-browser"),
            (self.ci["jobs"]["apple-tls"], "macos-apple-tls"),
            (self.ci["jobs"]["desktop-workers-macos"], "macos-workers"),
            (self.mobile["jobs"]["ios"], "macos-ios"),
        )
        for job, fallback in jobs:
            concurrency = job["concurrency"]
            self.assertEqual(concurrency["cancel-in-progress"], False)
            self.assertEqual(concurrency["queue"], "max")
            self.assertEqual(
                concurrency["group"],
                "${{ "
                + condition
                + " && format('macos-gate-{0}-{1}', github.run_id, github.run_attempt) || "
                + f"format('{fallback}-{{0}}-{{1}}', github.run_id, github.run_attempt) }}}}",
            )

    def test_pull_request_quality_gate_launches_four_macos_jobs(self):
        self.assertEqual(
            self.quality["jobs"]["check-0"]["uses"], "./.github/workflows/ci.yml"
        )
        self.assertEqual(
            self.quality["jobs"]["check-2"]["uses"], "./.github/workflows/mobile.yml"
        )
        direct = []
        for name, document in (("ci.yml", self.ci), ("mobile.yml", self.mobile)):
            for job_id, job in document["jobs"].items():
                runs_on = job.get("runs-on")
                if isinstance(runs_on, str) and "macos" in runs_on:
                    direct.append((name, job_id, runs_on))
        self.assertEqual(
            set(direct),
            {
                ("ci.yml", "apple-tls", "macos-26-intel"),
                ("ci.yml", "desktop-workers-macos", "macos-26-intel"),
                ("mobile.yml", "ios", "macos-26-intel"),
            },
        )
        matrix = self.ci["jobs"]["desktop-workers"]["strategy"]["matrix"]
        self.assertEqual(matrix["os"], ["ubuntu-latest", "windows-latest"])
        self.assertFalse(
            any(str(value).startswith("macos") for value in matrix["os"])
        )
        total = len(direct) + len(self.required_macos_browser_targets())
        self.assertEqual(total, 4)
        self.assertGreaterEqual(total, 3)
        self.assertLessEqual(total, 4)

    def test_consolidated_macos_job_keeps_every_worker_suite_and_check(self):
        job = self.ci["jobs"]["desktop-workers-macos"]
        scripts = "\n".join(str(step.get("run", "")) for step in job["steps"])
        for token in (
            "for plugin in frigate home-assistant kerberos ring camera-common worker-protocol",
            "cargo fmt --manifest-path",
            "cargo clippy --locked --manifest-path",
            "cargo test --locked --manifest-path",
            "desktop-plugins/home-assistant/Cargo.toml tls_key_policy",
            "for plugin in frigate home-assistant kerberos ring",
            "prepare-plugin-package.py",
        ):
            self.assertIn(token, scripts)
        uploads = [
            step
            for step in job["steps"]
            if str(step.get("uses", "")).startswith("actions/upload-artifact@")
        ]
        self.assertEqual(
            [step["with"]["name"] for step in uploads], ["tls-policy-ha-macos"]
        )


if __name__ == "__main__":
    unittest.main()
