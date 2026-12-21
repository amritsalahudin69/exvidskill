from pathlib import Path
import json
import tempfile
import unittest

from tsa_tools.check_provenance import check, normalized_digest
from tsa_tools.validate_tsa import validate


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for name in ("buildcharacter", "execution", "governance"):
            (self.root / name).mkdir()
        self.source = self.root / "buildcharacter/EXAMPLE_CONTRACT_v1.0.0.md"
        self.source.write_text("# Example\n\n**Version:** 1.0.0\n**Status:** Proposed\n**Supersedes:** `old.md`\n", encoding="utf-8")
        findings = validate(self.root)
        self.assertEqual(len(findings), 1)
        self.ledger = {"schema": 1, "status": "REVIEW_CANDIDATE", "entries": [
            {"finding": vars(findings[0]), "source_normalized_sha256": normalized_digest(self.source), "reason": "Historical predecessor."}
        ]}
        self.save()

    def tearDown(self):
        self.temp.cleanup()

    def save(self):
        (self.root / "governance/provenance_baseline.json").write_text(json.dumps(self.ledger), encoding="utf-8")

    def test_exact_provenance_passes(self):
        self.assertEqual(check(self.root), [])

    def test_changed_source_fails_even_if_finding_unchanged(self):
        self.source.write_text(self.source.read_text(encoding="utf-8") + "\nChanged.", encoding="utf-8")
        self.assertTrue(any("Source changed" in x for x in check(self.root)))

    def test_stale_warning_fails(self):
        (self.source.parent / "old.md").write_text("# Historical\n", encoding="utf-8")
        self.assertTrue(any("Stale ledger entry" in x for x in check(self.root)))

    def test_active_missing_dependency_cannot_be_waived(self):
        self.source.write_text(self.source.read_text(encoding="utf-8") + "\n**Companion:** `missing.md`\n", encoding="utf-8")
        self.ledger["entries"] = [{"finding": vars(f), "source_normalized_sha256": normalized_digest(self.source), "reason": "Attempted waiver"} for f in validate(self.root)]
        self.save()
        self.assertTrue(any("Not eligible" in x for x in check(self.root)))

    def test_new_warning_fails(self):
        extra = self.root / "execution/OTHER_CONTRACT_v1.0.0.md"
        extra.write_text("# Extra\n**Version:** 2.0.0\n**Status:** Proposed\n", encoding="utf-8")
        self.assertTrue(any("Unreviewed finding" in x for x in check(self.root)))

    def test_crlf_portable(self):
        raw = self.source.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.source.write_bytes(raw)
        self.assertEqual(check(self.root), [])
