from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exvidskill_registry import CharacterRegistry, RegistryError, RevisionRequired, SourceConflict
from exvidskill_registry.registry import REGISTRY_RELATIVE_PATH


CLI = Path(__file__).resolve().parents[1] / "registry_cli.py"


class CharacterRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "assets").mkdir()
        (self.root / "assets" / "hero.asset").write_bytes(b"synthetic registry fixture only")
        self.registry = CharacterRegistry(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def register(self, character_id="char_test_01", revision="r1", asset="assets/hero.asset"):
        return self.registry.register_asset(
            asset,
            character_id=character_id,
            asset_revision=revision,
            body_plan="synthetic-test-fixture",
            provenance={"source": "unit-test fixture"},
        )

    def test_persistence_across_processes(self):
        result = self.register()
        completed = subprocess.run(
            [
                sys.executable, "-B", str(CLI),
                "--project-root", str(self.root), "list",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        listed = json.loads(completed.stdout)
        self.assertEqual(listed[0]["characterId"], result["characterId"])
        self.assertEqual(listed[0]["sourceStatus"], "CURRENT")
        self.assertTrue((self.root / REGISTRY_RELATIVE_PATH).is_file())
        self.assertEqual(
            json.loads((self.root / REGISTRY_RELATIVE_PATH).read_text(encoding="utf-8"))["namespace"],
            "EXVIDSkill",
        )

    def test_identical_reregistration_is_idempotent(self):
        first = self.registry.register_asset(
            "assets/hero.asset",
            body_plan="synthetic-test-fixture",
            provenance={"source": "unit-test fixture"},
        )
        second = self.registry.register_asset(
            "assets/hero.asset",
            body_plan="synthetic-test-fixture",
            provenance={"source": "unit-test fixture"},
        )
        self.assertEqual(first["characterId"], second["characterId"])
        self.assertEqual(len(self.registry.inspect(first["characterId"])["revisions"]), 1)

    def test_reuse_does_not_modify_source(self):
        before = (self.root / "assets" / "hero.asset").read_bytes()
        registered = self.register()
        reused = self.registry.reuse(registered["characterId"])
        after = (self.root / "assets" / "hero.asset").read_bytes()
        self.assertEqual(reused["sourceStatus"], "CURRENT")
        self.assertEqual(before, after)
        self.assertEqual(hashlib.sha256(after).hexdigest(), reused["sourceSha256"])

    def test_approved_revision_appends_and_keeps_identity(self):
        first = self.register()
        (self.root / "assets" / "hero-r2.asset").write_bytes(b"approved synthetic revision")
        second = self.registry.register_approved_revision(
            first["characterId"],
            "assets/hero-r2.asset",
            asset_revision="r2",
            body_plan="synthetic-test-fixture",
            provenance={"source": "unit-test fixture"},
            approval_ref="TEST-APPROVAL-01",
        )
        inspected = self.registry.inspect(first["characterId"])
        self.assertEqual(second["characterId"], first["characterId"])
        self.assertEqual([r["assetRevision"] for r in inspected["revisions"]], ["r1", "r2"])
        self.assertEqual(inspected["revisions"][0]["sourceStatus"], "CURRENT")
        self.assertEqual(inspected["revisions"][1]["provenance"]["approvalRef"], "TEST-APPROVAL-01")

    def test_approved_revision_can_track_changed_asset_at_same_path(self):
        first = self.register()
        source = self.root / "assets" / "hero.asset"
        source.write_bytes(b"approved in-place synthetic revision")
        self.assertEqual(
            self.registry.detect(first["characterId"])[0]["sourceStatus"],
            "CHANGED",
        )

        second = self.registry.register_approved_revision(
            first["characterId"],
            "assets/hero.asset",
            asset_revision="r2",
            body_plan="synthetic-test-fixture",
            provenance={"source": "unit-test fixture"},
            approval_ref="TEST-APPROVAL-IN-PLACE",
        )

        inspected = self.registry.inspect(first["characterId"])
        self.assertEqual(second["characterId"], first["characterId"])
        self.assertEqual(len(inspected["revisions"]), 2)
        self.assertEqual(inspected["revisions"][0]["sourceStatus"], "CHANGED")
        self.assertEqual(inspected["revisions"][1]["sourceStatus"], "CURRENT")
        self.assertEqual(
            inspected["revisions"][1]["provenance"]["approvalRef"],
            "TEST-APPROVAL-IN-PLACE",
        )

    def test_changed_and_missing_sources_are_detected(self):
        registered = self.register()
        source = self.root / "assets" / "hero.asset"
        source.write_bytes(b"changed fixture")
        self.assertEqual(self.registry.detect(registered["characterId"])[0]["sourceStatus"], "CHANGED")
        with self.assertRaises(RegistryError):
            self.registry.reuse(registered["characterId"])
        source.unlink()
        self.assertEqual(self.registry.detect(registered["characterId"])[0]["sourceStatus"], "MISSING")

    def test_duplicate_identity_and_source_conflicts_are_rejected(self):
        self.register()
        (self.root / "assets" / "other.asset").write_bytes(b"other fixture")
        with self.assertRaises(SourceConflict):
            self.registry.register_asset(
                "assets/other.asset",
                character_id="char_test_01",
                asset_revision="r1",
                body_plan="different",
                provenance={"source": "unit-test fixture"},
            )
        with self.assertRaises(SourceConflict):
            self.registry.register_asset(
                "assets/hero.asset",
                character_id="char_test_02",
                asset_revision="r1",
                body_plan="synthetic-test-fixture",
                provenance={"source": "unit-test fixture"},
            )

    def test_invalid_inputs_and_corrupt_records_are_rejected(self):
        with self.assertRaises(RegistryError):
            self.registry.register_asset(
                "assets/hero.asset",
                character_id="../outside",
                body_plan="test",
                provenance={"source": "fixture"},
            )
        with self.assertRaises(RegistryError):
            self.registry.register_asset(
                "C:/machine/local/asset.glb",
                character_id="portable",
                body_plan="test",
                provenance={"source": "fixture"},
            )
        self.register()
        registry_path = self.root / REGISTRY_RELATIVE_PATH
        data = json.loads(registry_path.read_text(encoding="utf-8"))
        data["characters"]["char_test_01"]["revisions"][0]["sourceSha256"] = "bad"
        registry_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(RegistryError):
            self.registry.list_characters()

    def test_changed_source_cannot_silently_overwrite_revision(self):
        self.register()
        (self.root / "assets" / "hero.asset").write_bytes(b"changed without approval")
        with self.assertRaises(RevisionRequired):
            self.registry.register_asset(
                "assets/hero.asset",
                character_id="char_test_01",
                asset_revision="r1",
                body_plan="synthetic-test-fixture",
                provenance={"source": "unit-test fixture"},
            )
        self.assertEqual(len(self.registry.inspect("char_test_01")["revisions"]), 1)

    def test_revision_requires_approval_reference(self):
        registered = self.register()
        (self.root / "assets" / "hero-r2.asset").write_bytes(b"new fixture")
        with self.assertRaises(RegistryError):
            self.registry.register_approved_revision(
                registered["characterId"],
                "assets/hero-r2.asset",
                asset_revision="r2",
                body_plan="synthetic-test-fixture",
                provenance={"source": "unit-test fixture"},
                approval_ref="",
            )


if __name__ == "__main__":
    unittest.main()
