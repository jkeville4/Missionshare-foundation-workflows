# Copyright 2026 MissionShare Foundation and MissionShare Corporation
# SPDX-License-Identifier: Apache-2.0
"""Checks on the published release and the generated catalog. Run: python -m unittest discover -s tests"""
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = [sys.executable, str(ROOT / "tools" / "commons.py")]


def run(*args):
    return subprocess.run(TOOL + list(args), cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


class ReleaseTests(unittest.TestCase):
    def test_verify_passes(self):
        result = run("verify")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("All files match the manifest.", result.stdout)

    def test_catalog_is_up_to_date(self):
        result = run("catalog", "--check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_list_counts_all_contracts(self):
        result = run("list")
        self.assertIn("180 contracts in total.", result.stdout)

    def test_short_workflow_ids(self):
        for name in ("WF-001", "wf001", "wf-1", "npo-wf001-pantry-multilingual-triage-v1"):
            result = run("show", name)
            self.assertEqual(result.returncode, 0, name)
            self.assertIn("npo-wf001-pantry-multilingual-triage-v1", result.stdout)

    def test_prompt_contains_limits_and_schema(self):
        result = run("prompt", "WF-001")
        self.assertIn("Never auto-deny emergency food assistance", result.stdout)
        self.assertIn('"additionalProperties": false', result.stdout)


@unittest.skipUnless(__import__("importlib").util.find_spec("jsonschema"), "needs the jsonschema package")
class SchemaTests(unittest.TestCase):
    def test_check_passes(self):
        result = run("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_valid_sample(self):
        result = run("validate", "WF-001", "examples/wf001-pantry-intake.sample.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_sample_reports_both_problems(self):
        result = run("validate", "WF-001", "examples/wf001-pantry-intake.invalid.sample.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("VEGAN", result.stdout)
        self.assertIn("Valid Pantry Household Size", result.stdout)


if __name__ == "__main__":
    unittest.main()
