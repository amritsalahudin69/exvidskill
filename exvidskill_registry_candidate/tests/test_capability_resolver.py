from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exvidskill_registry import (
    CapabilityResolver,
    CharacterRegistry,
    RigCapabilityStore,
    capability_definition_hash,
    create_capability_record,
    create_rig_profile,
    create_validation_evidence,
)

CLI = Path(__file__).resolve().parents[1] / "registry_cli.py"


class CapabilityResolverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "assets").mkdir()
        self.asset_path = self.root / "assets" / "character.asset"
        self.asset_path.write_bytes(b"synthetic registry fixture only")
        self.asset_hash = hashlib.sha256(self.asset_path.read_bytes()).hexdigest()
        self.store = RigCapabilityStore(self.root)
        self.registry = CharacterRegistry(self.root)
        self.resolver = CapabilityResolver(self.registry)

    def tearDown(self):
        self.temp.cleanup()

    def rig(
        self,
        *,
        character_id="char_fixture",
        revision="r1",
        body_plan="biped",
        controls=None,
        mode="PROCEDURAL_RIG",
        profile_version=1,
    ):
        record = create_rig_profile(
            character_id=character_id,
            asset_revision=revision,
            asset_source_sha256=self.asset_hash,
            body_plan=body_plan,
            rig_mode=mode,
            control_map=controls if controls is not None else {
                "root": "root",
                "left_leg": "leg_l",
                "right_leg": "leg_r",
                "pelvis": "pelvis",
            },
            axes={"forward": "-Z", "up": "+Y"},
            units="project_unit",
            origin="asset-origin",
            profile_version=profile_version,
            contact_profile={"mode": "grounded", "supportPoints": ["left_sole", "right_sole"]},
        )
        return record, self.store.write_rig_profile(record)

    @staticmethod
    def action(
        action_id="walk",
        *,
        status="SUPPORTED",
        required_controls=None,
        parameters=None,
        policy="IN_PLACE",
        reason=None,
        evidence=None,
    ):
        record = {
            "actionId": action_id,
            "status": status,
            "requiredRigControls": required_controls or ["left_leg", "right_leg"],
            "parameters": parameters if parameters is not None else {
                "speed": {"type": "number", "min": 0.0, "max": 3.0, "required": True},
            },
            "rootMotionPolicy": policy if status == "SUPPORTED" else None,
        }
        if reason:
            record["reason"] = reason
        if evidence:
            record["validationEvidence"] = evidence
        return record

    def character(
        self,
        *,
        body_plan="biped",
        controls=None,
        actions=None,
        mode="PROCEDURAL_RIG",
        evidence=False,
        adapter_id="fixture-adapter",
        adapter_version="1.0",
        profile_version=1,
        capability_version=1,
    ):
        rig_profile, rig_ref = self.rig(
            body_plan=body_plan,
            controls=controls,
            mode=mode,
            profile_version=profile_version,
        )
        action_list = actions or [self.action()]
        adapters = [{"adapterId": adapter_id, "versions": [adapter_version]}]
        cap_draft = create_capability_record(
            character_id="char_fixture",
            asset_revision="r1",
            asset_source_sha256=self.asset_hash,
            body_plan=body_plan,
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=adapters,
            actions=action_list,
            capability_version=capability_version,
        )
        artifact_ref = None
        if evidence:
            artifact = self.root / "assets" / "runtime-evidence.txt"
            definition_hash = capability_definition_hash(cap_draft)
            artifact_data = {
                "recordType": "EXVID_RUNTIME_VALIDATION_RESULT",
                "recordSchemaVersion": 1,
                "characterId": "char_fixture",
                "assetRevision": "r1",
                "assetSourceSha256": self.asset_hash,
                "rigProfileHash": rig_profile["contentHash"],
                "capabilityDefinitionHash": definition_hash,
                "actionId": action_list[0]["actionId"],
                "adapterId": adapter_id,
                "adapterVersion": adapter_version,
                "result": "PASS",
                "verifier": "synthetic-test-fixture",
                "runtimeVersion": "synthetic-runtime-0",
                "verifiedAt": "2026-12-22T00:00:00Z",
            }
            artifact.write_text(json.dumps(artifact_data, sort_keys=True), encoding="utf-8")
            evidence_record = create_validation_evidence(
                self.root,
                character_id="char_fixture",
                asset_revision="r1",
                asset_source_sha256=self.asset_hash,
                rig_profile_hash=rig_profile["contentHash"],
                capability_definition_hash_value=definition_hash,
                action_id=action_list[0]["actionId"],
                adapter_id=adapter_id,
                adapter_version=adapter_version,
                result="PASS",
                verifier="synthetic-test-fixture",
                runtime_version="synthetic-runtime-0",
                verified_at="2026-12-22T00:00:00Z",
                artifact_ref="assets/runtime-evidence.txt",
            )
            evidence_ref = self.store.write_evidence_record(evidence_record)
            artifact_ref = {
                "recordRef": evidence_ref,
                "recordHash": evidence_record["recordHash"],
            }
            action_list[0]["validationEvidence"] = artifact_ref
        capability = create_capability_record(
            character_id="char_fixture",
            asset_revision="r1",
            asset_source_sha256=self.asset_hash,
            body_plan=body_plan,
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=adapters,
            actions=action_list,
            capability_version=capability_version,
        )
        capability_ref = self.store.write_capability_record(capability)
        self.registry.register_asset(
            "assets/character.asset",
            character_id="char_fixture",
            asset_revision="r1",
            body_plan=body_plan,
            provenance={"source": "synthetic unit test fixture"},
            rig_ref=rig_ref,
            capability_ref=capability_ref,
        )
        return rig_profile, rig_ref, capability, capability_ref, artifact_ref

    def resolve(self, action_id="walk", **kwargs):
        return self.resolver.resolve(
            "char_fixture",
            action_id,
            adapter_id="fixture-adapter",
            adapter_version="1.0",
            **kwargs,
        )

    def test_humanoid_profile_resolves_without_claiming_runtime_verification(self):
        profile, _, _, _, _ = self.character(body_plan="humanoid")
        result = self.resolve(parameters={"speed": 1.25})
        self.assertEqual(profile["rigMode"], "PROCEDURAL_RIG")
        self.assertEqual(result["status"], "RESOLVED_DECLARATION")
        self.assertEqual(result["structuralCompatibility"], "COMPATIBLE")
        self.assertEqual(result["runtimeVerification"], "NOT_PROVIDED")
        self.assertTrue(result["reusable"])
        self.assertEqual(result["resolvedCapability"]["action"]["actionId"], "walk")

    def test_non_humanoid_wheeled_profile_uses_its_own_controls(self):
        profile, _, _, _, _ = self.character(
            body_plan="wheeled",
            mode="HYBRID_RIG",
            controls={"root": "root", "front_wheel": "wheel_f", "rear_wheel": "wheel_r"},
            actions=[self.action(required_controls=["front_wheel", "rear_wheel"])],
        )
        result = self.resolve(parameters={"speed": 2.0})
        self.assertEqual(profile["bodyPlan"], "wheeled")
        self.assertEqual(result["status"], "RESOLVED_DECLARATION")
        self.assertEqual(result["structuralCompatibility"], "COMPATIBLE")

    def test_unknown_profile_versions_are_incompatible(self):
        self.character(profile_version=2)
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "UNSUPPORTED_RIG_PROFILE_VERSION")

    def test_unknown_capability_versions_are_incompatible(self):
        self.character(capability_version=2)
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "UNSUPPORTED_CAPABILITY_VERSION")

    def test_missing_rig_profile_is_reported(self):
        self.registry.register_asset(
            "assets/character.asset",
            character_id="char_fixture",
            asset_revision="r1",
            body_plan="biped",
            provenance={"source": "synthetic unit test fixture"},
        )
        result = self.resolve()
        self.assertEqual(result["status"], "MISSING_RIG_PROFILE")

    def test_cli_resolves_declared_capability(self):
        self.character()
        completed = subprocess.run(
            [
                sys.executable, "-B", str(CLI),
                "--project-root", str(self.root),
                "resolve-capability", "char_fixture", "walk",
                "--adapter-id", "fixture-adapter",
                "--adapter-version", "1.0",
                "--parameters", '{"speed":1.25}',
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(json.loads(completed.stdout)["status"], "RESOLVED_DECLARATION")

    def test_unsupported_action_is_explicit(self):
        self.character(
            body_plan="wheeled",
            mode="HYBRID_RIG",
            controls={"root": "root", "front_wheel": "wheel_f"},
            actions=[
                self.action(
                    "recover",
                    status="UNSUPPORTED",
                    reason="Recovery is applicable but not declared by this adapter.",
                )
            ],
        )
        result = self.resolve("recover")
        self.assertEqual(result["status"], "ACTION_UNSUPPORTED")
        self.assertEqual(result["declaration"], "UNSUPPORTED")
        self.assertFalse(result["reusable"])

    def test_missing_required_control_returns_bounded_extension(self):
        self.character(
            controls={"root": "root", "left_leg": "leg_l"},
            actions=[self.action(required_controls=["left_leg", "right_leg"])],
        )
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "MISSING_REQUIRED_CONTROL")
        self.assertEqual(result["missingRigControls"], ["right_leg"])
        self.assertIn("Do not rebuild", result["recommendation"])

    def test_out_of_range_and_undeclared_parameters_are_rejected(self):
        self.character()
        out_of_range = self.resolve(parameters={"speed": 3.1})
        undeclared = self.resolve(parameters={"speed": 1, "jump_height": 2})
        self.assertEqual(out_of_range["status"], "INVALID_ACTION_PARAMETERS")
        self.assertEqual(undeclared["status"], "INVALID_ACTION_PARAMETERS")

    def test_tampered_rig_profile_hash_is_detected(self):
        _, rig_ref, _, _, _ = self.character()
        path = self.root.joinpath(*Path(rig_ref).parts)
        record = json.loads(path.read_text(encoding="utf-8"))
        record["controlMap"]["pelvis"] = "tampered"
        path.write_text(json.dumps(record), encoding="utf-8")
        self.assertEqual(self.resolve()["status"], "INVALID_RIG_PROFILE")

    def test_tampered_capability_hash_is_detected(self):
        _, _, _, capability_ref, _ = self.character()
        path = self.root.joinpath(*Path(capability_ref).parts)
        record = json.loads(path.read_text(encoding="utf-8"))
        record["actions"][0]["parameters"]["speed"]["max"] = 99
        path.write_text(json.dumps(record), encoding="utf-8")
        self.assertEqual(self.resolve()["status"], "INVALID_CAPABILITY_RECORD")

    def test_asset_revision_mismatch_makes_rig_profile_stale(self):
        _, rig_ref, capability, capability_ref, _ = self.character()
        second_path = self.root / "assets" / "character-r2.asset"
        second_path.write_bytes(self.asset_path.read_bytes())
        self.registry.register_approved_revision(
            "char_fixture",
            "assets/character-r2.asset",
            asset_revision="r2",
            body_plan="biped",
            provenance={"source": "synthetic unit test fixture"},
            approval_ref="TEST-APPROVAL-R2",
            rig_ref=rig_ref,
            capability_ref=capability_ref,
        )
        result = self.resolve(revision="r2")
        self.assertEqual(result["status"], "STALE_RIG_PROFILE")

    def test_missing_evidence_keeps_declaration_unverified(self):
        self.character()
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "RESOLVED_DECLARATION")
        self.assertEqual(result["runtimeVerification"], "NOT_PROVIDED")

    def test_stale_evidence_artifact_cannot_remain_verified(self):
        self.character(evidence=True)
        artifact = self.root / "assets" / "runtime-evidence.txt"
        artifact.write_bytes(b"artifact changed after registration")
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "STALE_EVIDENCE")
        self.assertEqual(result["runtimeVerification"], "STALE")
        self.assertFalse(result["reusable"])

    def test_present_but_malformed_evidence_artifact_is_not_verified(self):
        self.character(evidence=True)
        artifact = self.root / "assets" / "runtime-evidence.txt"
        artifact.write_text("file exists but is not a validation result", encoding="utf-8")
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "STALE_EVIDENCE")
        self.assertEqual(result["runtimeVerification"], "STALE")

    def test_bound_evidence_is_verified_separately_from_declaration(self):
        self.character(evidence=True)
        result = self.resolve(parameters={"speed": 1})
        self.assertEqual(result["status"], "RESOLVED_VERIFIED")
        self.assertEqual(result["declaration"], "SUPPORTED")
        self.assertEqual(result["structuralCompatibility"], "COMPATIBLE")
        self.assertEqual(result["runtimeVerification"], "VERIFIED")
        self.assertIn("synthetic-test-fixture", result["evidence"]["verifier"])

    def test_incompatible_adapter_is_rejected(self):
        self.character()
        result = self.resolver.resolve(
            "char_fixture",
            "walk",
            adapter_id="other-adapter",
            adapter_version="1.0",
            parameters={"speed": 1},
        )
        self.assertEqual(result["status"], "INCOMPATIBLE_ADAPTER")
        self.assertFalse(result["reusable"])

    def test_action_resolution_does_not_modify_asset_or_rig_profile(self):
        _, rig_ref, _, _, _ = self.character()
        asset_before = self.asset_path.read_bytes()
        rig_path = self.root.joinpath(*Path(rig_ref).parts)
        rig_before = rig_path.read_bytes()
        for speed in (0.5, 1.0, 2.5):
            self.assertTrue(self.resolve(parameters={"speed": speed})["reusable"])
        self.assertEqual(self.asset_path.read_bytes(), asset_before)
        self.assertEqual(rig_path.read_bytes(), rig_before)


if __name__ == "__main__":
    unittest.main()
