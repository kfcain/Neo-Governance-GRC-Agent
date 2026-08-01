#!/usr/bin/env python3
"""Tests for CR26 documentation alignment automation."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import cr26_docctl as docctl  # noqa: E402


class Cr26DocTests(unittest.TestCase):
    def test_validate_cli_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "cr26_docctl.py"), "validate"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS", proc.stdout)

    def test_scope_ids_unique_and_referenced(self) -> None:
        scope = docctl.load_json(docctl.SCOPE_PATH)
        ids = docctl.collect_scope_ids(scope)
        self.assertGreaterEqual(len(ids), 10)
        sdr = docctl.load_json(docctl.SDR_PATH)
        refs = docctl.extract_scope_refs(sdr)
        for ref in refs:
            if ref.startswith(("PLT-", "AST-", "IR-", "FLOW-", "TPR-")):
                self.assertIn(ref, ids, f"SDR references missing scope id {ref}")

    def test_scg_matches_system_fixtures(self) -> None:
        scg = docctl.load_json(docctl.SCG_PATH)
        for setting in scg["settings"]:
            path = ROOT / setting["systemPath"]
            cfg = docctl.parse_simple_yaml(path)
            self.assertEqual(
                cfg[setting["configKey"]],
                setting["secureDefault"],
                setting["id"],
            )

    def test_change_records_cover_system_paths(self) -> None:
        scope = docctl.load_json(docctl.SCOPE_PATH)
        required = docctl.system_paths_from_scope(scope)
        records = [r for r in docctl.load_change_records() if r["status"] != "rejected"]
        covered = {sc["path"] for rec in records for sc in rec["systemChanges"]}
        self.assertTrue(required.issubset(covered), sorted(required - covered))

    def test_ledger_matches_records(self) -> None:
        records = docctl.load_change_records()
        ledger = docctl.load_json(docctl.LEDGER_PATH)
        self.assertEqual(
            sorted(r["id"] for r in records),
            sorted(e["id"] for e in ledger["entries"]),
        )

    def test_metadata_hashes_current(self) -> None:
        for artifact, path in (
            ("scope", docctl.SCOPE_PATH),
            ("cpo", docctl.CPO_PATH),
            ("sdr", docctl.SDR_PATH),
            ("scg", docctl.SCG_PATH),
        ):
            meta = docctl.load_json(docctl.META_DIR / f"{artifact}.meta.json")
            self.assertEqual(meta["contentSha256"], docctl.sha256_file(path), artifact)


    def test_standard_matches_fixtures(self) -> None:
        std_path = ROOT / "standards" / "STD-SSO-SESSION.json"
        if not std_path.exists():
            self.skipTest("no SSO standard")
        std = docctl.load_json(std_path)
        for setting in std.get("settings", []):
            cfg = docctl.parse_simple_yaml(ROOT / setting["systemPath"])
            self.assertEqual(cfg[setting["configKey"]], setting["secureDefault"], setting["id"])



if __name__ == "__main__":
    unittest.main()
