from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tsa_tools.contract_validator import validate as validate_contracts
from tsa_tools.duplicate_validator import validate as validate_duplicates
from tsa_tools.validate_tsa import validate as validate_integrated


class TsaToolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "buildcharacter").mkdir()
        (self.root / "execution").mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def contract(self, relative: str, version: str = "1.0.0",
                 status: str = "Revised production standard",
                 extra: str = "") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"# Test Contract\n\n"
            f"**Contract ID:** `TSA-TEST`\n"
            f"**Version:** {version}\n"
            f"**Status:** {status}\n\n"
            f"{extra}\n",
            encoding="utf-8",
        )
        return path

    def test_valid_contract_metadata(self) -> None:
        self.contract("buildcharacter/TEST_CONTRACT_v1.0.0.md")
        findings = validate_contracts(self.root)
        self.assertEqual([], findings)

    def test_missing_metadata(self) -> None:
        path = self.root / "execution" / "01_TEST_CONTRACT.md"
        path.write_text("# Test Contract\n\nNo metadata headers.\n", encoding="utf-8")
        findings = validate_contracts(self.root)
        codes = [f.code for f in findings]
        self.assertIn("MISSING_METADATA", codes)

    def test_filename_header_version_mismatch(self) -> None:
        self.contract("buildcharacter/TEST_CONTRACT_v1.0.0.md", version="2.0.0")
        findings = validate_contracts(self.root)
        self.assertTrue(any(f.code == "VERSION_MISMATCH" for f in findings))

    def test_exact_duplicate_detection(self) -> None:
        one = self.contract("buildcharacter/DUP_CONTRACT_v1.0.0.md")
        two = self.root / "execution/reuse/DUP_CONTRACT_v1.0.0.md"
        two.parent.mkdir(parents=True)
        two.write_bytes(one.read_bytes())
        findings = validate_duplicates(self.root)
        self.assertEqual(1, len(findings))
        self.assertEqual("EXACT_DUPLICATE", findings[0].code)

    def test_changed_content_preserved_filename_not_duplicate(self) -> None:
        one = self.contract("buildcharacter/SAME_NAME_CONTRACT_v1.0.0.md")
        two = self.root / "execution/reuse/SAME_NAME_CONTRACT_v1.0.0.md"
        two.parent.mkdir(parents=True)
        two.write_text(one.read_text(encoding="utf-8") + "\nChanged.\n", encoding="utf-8")
        findings = validate_duplicates(self.root)
        self.assertEqual([], findings)

    def test_broken_internal_reference(self) -> None:
        self.contract(
            "buildcharacter/01_TEST_CONTRACT_v1.0.0.md",
            extra="Companion: `../execution/MISSING_CONTRACT.md`.",
        )
        findings = validate_contracts(self.root)
        self.assertTrue(any(f.code == "BROKEN_REFERENCE" for f in findings))

    def test_missing_companion_contract(self) -> None:
        self.contract(
            "execution/core/01_TEST_CONTRACT_v1.0.0.md",
            extra="Sibling: `02_MISSING_CONTRACT.md`.",
        )
        findings = validate_contracts(self.root)
        self.assertTrue(any("MISSING_CONTRACT" in f.message for f in findings))

    def test_proposed_status_is_not_upgraded(self) -> None:
        self.contract(
            "execution/core/01_TEST_CONTRACT_v0.1.0.md",
            version="0.1.0",
            status="PROPOSED / NOT ADOPTED",
        )
        findings = validate_integrated(self.root)
        self.assertFalse(any("ADOPTED" in f.message and f.code != "EXACT_DUPLICATE" for f in findings))

    def test_nested_unicode_special_character_discovery(self) -> None:
        self.contract("execution/presentation & 渲染/合同 _ 特殊_&_CONTRACT_v1.2.0.md", version="1.2.0")
        findings = validate_contracts(self.root)
        self.assertEqual([], findings)

    def test_empty_and_malformed_documents(self) -> None:
        empty = self.root / "execution" / "EMPTY.md"
        empty.write_text("", encoding="utf-8")
        malformed = self.root / "execution" / "MALFORMED.md"
        malformed.write_bytes(b"\xff\xfe\xfa")
        findings = validate_contracts(self.root)
        self.assertGreaterEqual(len(findings), 2)
        self.assertTrue(all(f.code in ("EMPTY_DOCUMENT", "MISSING_METADATA") for f in findings))

    def test_multiple_findings_and_strict_exit_code(self) -> None:
        self.contract("buildcharacter/BAD_CONTRACT_v1.0.0.md", version="2.0.0",
                      extra="Companion: `missing.md`.")
        script = Path(__file__).resolve().parents[1] / "validate_tsa.py"
        result = subprocess.run(
            [sys.executable, str(script), "--strict", str(self.root)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(1, result.returncode)
        self.assertIn("SUMMARY:", result.stdout)
        self.assertGreaterEqual(len([line for line in result.stdout.splitlines() if line.startswith("[")]), 1)

    def test_process_exit_zero_for_valid_fixture(self) -> None:
        self.contract("buildcharacter/VALID_CONTRACT_v1.0.0.md")
        script = Path(__file__).resolve().parents[1] / "validate_tsa.py"
        result = subprocess.run(
            [sys.executable, str(script), str(self.root)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, result.returncode)

    def test_historical_predecessor_is_visible_warning(self) -> None:
        self.contract("buildcharacter/TEST_CONTRACT_v1.0.0.md",
                      extra="**Supersedes:** `old.md`")
        findings = validate_contracts(self.root)
        self.assertEqual([("HISTORICAL_REFERENCE", "WARNING")],
                         [(f.code, f.severity) for f in findings])

    def test_external_provenance_is_not_active_companion(self) -> None:
        self.contract("execution/TEST_CONTRACT_v1.0.0.md",
                      extra="**Historical primary source (external; not bundled):** `old.md`\nCompanion: `required.md`")
        findings = validate_contracts(self.root)
        self.assertEqual({("EXTERNAL_PROVENANCE", "WARNING"), ("BROKEN_REFERENCE", "ERROR")},
                         {(f.code, f.severity) for f in findings})

    def test_historical_report_exception_is_narrow(self) -> None:
        path = self.root / "execution/TSA_R0_GOVERNANCE_RECONCILIATION.md"
        path.write_text("| R0-05 | points to obsolete `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md` after confirming |\nCompanion: `required.md`",
                        encoding="utf-8")
        findings = validate_contracts(self.root)
        self.assertEqual({("HISTORICAL_REFERENCE", "WARNING"), ("BROKEN_REFERENCE", "ERROR")},
                         {(f.code, f.severity) for f in findings})

    def test_cross_domain_same_filename_different_content(self) -> None:
        self.contract("buildcharacter/TEST_CONTRACT_v1.0.0.md")
        self.contract("execution/TEST_CONTRACT_v1.0.0.md", extra="Different content.")
        findings = validate_contracts(self.root)
        self.assertTrue(any(f.code == "CROSS_DOMAIN_VERSION_DRIFT" for f in findings))

    def test_contract_cli_warning_only_exits_zero(self) -> None:
        self.contract("buildcharacter/TEST_CONTRACT_v1.0.0.md", version="2.0.0")
        script = Path(__file__).resolve().parents[1] / "contract_validator.py"
        result = subprocess.run([sys.executable, str(script), str(self.root)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(0, result.returncode)
        self.assertIn("VERSION_MISMATCH", result.stdout)

    def pointer(self, relative: str, target: str, extra: str = "") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "# Legacy pointer\n\n**Version:** 1.0.0\n"
            "**Status:** COMPATIBILITY POINTER — not a motion specification\n"
            "**Document role:** COMPATIBILITY_POINTER\n"
            f"**Routing target:** `{target}`\n{extra}",
            encoding="utf-8")
        return path

    def test_valid_pointer_not_contract_drift(self) -> None:
        self.contract("execution/TEST_CONTRACT_v1.0.0.md")
        self.contract("buildcharacter/ROUTING.md")
        self.pointer("buildcharacter/TEST_CONTRACT_v1.0.0.md", "ROUTING.md")
        self.assertEqual([], validate_contracts(self.root))

    def test_missing_pointer_target_is_error(self) -> None:
        self.pointer("buildcharacter/TEST_CONTRACT_v1.0.0.md", "MISSING.md")
        self.assertTrue(any(f.code == "INVALID_COMPATIBILITY_POINTER" and f.severity == "ERROR"
                            for f in validate_contracts(self.root)))

    def test_pointer_with_rules_does_not_hide_drift(self) -> None:
        self.contract("execution/TEST_CONTRACT_v1.0.0.md")
        self.contract("buildcharacter/ROUTING.md")
        self.pointer("buildcharacter/TEST_CONTRACT_v1.0.0.md", "ROUTING.md", "## Rules\nMust change pose.")
        codes = {f.code for f in validate_contracts(self.root)}
        self.assertIn("INVALID_COMPATIBILITY_POINTER", codes)
        self.assertIn("CROSS_DOMAIN_VERSION_DRIFT", codes)

    def test_pointer_chain_is_error(self) -> None:
        self.contract("buildcharacter/ROUTING.md")
        self.pointer("buildcharacter/FIRST_CONTRACT_v1.0.0.md", "ROUTING.md")
        self.pointer("buildcharacter/SECOND_CONTRACT_v1.0.0.md", "FIRST_CONTRACT_v1.0.0.md")
        self.assertTrue(any(f.code == "INVALID_COMPATIBILITY_POINTER"
                            for f in validate_contracts(self.root)))

    def test_json_output_is_valid_and_deterministic(self) -> None:
        self.contract("buildcharacter/BAD_CONTRACT_v1.0.0.md", version="2.0.0")
        script = Path(__file__).resolve().parents[1] / "validate_tsa.py"
        command = [sys.executable, str(script), "--format", "json", str(self.root)]
        first = subprocess.run(command, capture_output=True, text=True, check=False)
        second = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(first.stdout, second.stdout)
        parsed = json.loads(first.stdout)
        self.assertIsInstance(parsed, list)


if __name__ == "__main__":
    unittest.main()
