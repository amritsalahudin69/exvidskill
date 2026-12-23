from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exvidskill_registry import (
    ADAPTER_ID,
    ADAPTER_VERSION,
    ActionDefinitionStore,
    AdapterBindingError,
    CharacterRegistry,
    ReferenceLocalTransformAdapter,
    RigCapabilityStore,
    UnsupportedMotionPolicy,
    create_capability_record,
    create_rig_profile,
    create_walk_action_definition,
)


FIXTURE_ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "rigs"


class MotionAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "assets" / "characters").mkdir(parents=True)
        (self.root / "assets" / "rigs").mkdir()
        self.registry = CharacterRegistry(self.root)
        self.records = RigCapabilityStore(self.root)
        self.action_store = ActionDefinitionStore(self.root)
        self.adapter = ReferenceLocalTransformAdapter(self.registry)
        self.definition = create_walk_action_definition()
        self.definition_ref = self.action_store.write(self.definition)

    def tearDown(self):
        self.temp.cleanup()

    def register_fixture(
        self,
        character_id: str,
        fixture_name: str,
        *,
        body_plan: str,
        rig_mode: str,
        control_map: dict[str, str],
        root_motion_policy: str = "IN_PLACE",
        action_definition: dict | None = None,
    ) -> tuple[str, Path, Path]:
        fixture_bytes = (FIXTURE_ROOT / fixture_name).read_bytes()
        rig_name = f"{character_id}.json"
        rig_source_ref = f"assets/rigs/{rig_name}"
        rig_path = self.root.joinpath(*Path(rig_source_ref).parts)
        rig_path.write_bytes(fixture_bytes)
        rig_document = json.loads(fixture_bytes)
        asset_ref = f"assets/characters/{character_id}.asset"
        asset_path = self.root.joinpath(*Path(asset_ref).parts)
        asset_path.write_bytes(f"synthetic canonical asset {character_id}".encode("utf-8"))
        asset_hash = hashlib.sha256(asset_path.read_bytes()).hexdigest()
        rig_hash = hashlib.sha256(fixture_bytes).hexdigest()
        rig_profile = create_rig_profile(
            character_id=character_id,
            asset_revision="r1",
            asset_source_sha256=asset_hash,
            body_plan=body_plan,
            rig_mode=rig_mode,
            control_map=control_map,
            axes=rig_document["axes"],
            units=rig_document["units"],
            origin=rig_document["origin"],
            contact_profile=(
                {"mode": "grounded", "supportPoints": ["left_foot", "right_foot"]}
                if body_plan == "humanoid"
                else {"mode": "wheel_contact", "supportPoints": ["front_wheel", "rear_wheel"]}
            ),
            rig_source_ref=rig_source_ref,
            rig_source_sha256=rig_hash,
        )
        rig_ref = self.records.write_rig_profile(rig_profile)
        action = action_definition or self.definition
        capability_action = {
            "actionId": action["actionId"],
            "status": "SUPPORTED",
            "requiredRigControls": action["requiredRigControls"],
            "parameters": {
                "rate": {
                    "type": "number",
                    "min": 0.25,
                    "max": 2.0,
                    "required": False,
                },
                "amplitude": {
                    "type": "number",
                    "min": 0.0,
                    "max": 0.6,
                    "required": False,
                },
            },
            "rootMotionPolicy": root_motion_policy,
        }
        capability = create_capability_record(
            character_id=character_id,
            asset_revision="r1",
            asset_source_sha256=asset_hash,
            body_plan=body_plan,
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=[
                {"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}
            ],
            actions=[capability_action],
        )
        capability_ref = self.records.write_capability_record(capability)
        self.registry.register_asset(
            asset_ref,
            character_id=character_id,
            asset_revision="r1",
            body_plan=body_plan,
            provenance={"source": "synthetic executable rig fixture"},
            rig_ref=rig_ref,
            capability_ref=capability_ref,
        )
        return rig_ref, rig_path, asset_path

    def humanoid(self, character_id: str, fixture_name: str):
        controls = (
            {
                "propulsion_left": "leg_driver_left",
                "propulsion_right": "leg_driver_right",
            }
            if fixture_name == "humanoid_alpha.json"
            else {
                "propulsion_left": "left_stride",
                "propulsion_right": "right_stride",
            }
        )
        return self.register_fixture(
            character_id,
            fixture_name,
            body_plan="humanoid",
            rig_mode="PROCEDURAL_RIG" if fixture_name == "humanoid_alpha.json" else "HYBRID_RIG",
            control_map=controls,
        )

    def test_compatible_binding_succeeds(self):
        self.humanoid("hero_alpha", "humanoid_alpha.json")
        context = self.adapter.bind("hero_alpha", self.definition_ref)
        self.assertEqual(context.action_definition_hash, self.definition["contentHash"])
        self.assertEqual(context.asset_revision, "r1")
        self.assertEqual(context.rig_profile["bodyPlan"], "humanoid")

    def test_incompatible_action_adapter_requirement_is_rejected(self):
        self.humanoid("hero_alpha", "humanoid_alpha.json")
        incompatible = create_walk_action_definition(adapter_id="other.adapter")
        incompatible_ref = self.action_store.write(incompatible)
        with self.assertRaises(AdapterBindingError):
            self.adapter.bind("hero_alpha", incompatible_ref)

    def test_stale_rig_source_binding_is_rejected(self):
        _, rig_path, _ = self.humanoid("hero_alpha", "humanoid_alpha.json")
        context = self.adapter.bind("hero_alpha", self.definition_ref)
        rig_path.write_text(rig_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        with self.assertRaises(AdapterBindingError):
            self.adapter.evaluate(context, 0.25)

    def test_evaluation_changes_local_pose_and_hierarchical_world_transform(self):
        self.humanoid("hero_alpha", "humanoid_alpha.json")
        context = self.adapter.bind("hero_alpha", self.definition_ref)
        initial = self.adapter.evaluate(context, 0.0)
        moved = self.adapter.evaluate(context, 0.25)
        self.assertAlmostEqual(
            moved["localTransforms"]["root/pelvis/left_leg"]["rotation"][0],
            0.35,
            places=7,
        )
        self.assertAlmostEqual(
            moved["localTransforms"]["root/pelvis/right_leg"]["rotation"][0],
            -0.35,
            places=7,
        )
        initial_foot = initial["worldMatrices"]["root/pelvis/left_leg/foot"]
        moved_foot = moved["worldMatrices"]["root/pelvis/left_leg/foot"]
        self.assertNotAlmostEqual(initial_foot[2][3], moved_foot[2][3], places=6)
        self.assertEqual(moved["rootMotionPolicy"], "IN_PLACE")

    def test_same_action_definition_reuses_two_compatible_rigs(self):
        self.humanoid("hero_alpha", "humanoid_alpha.json")
        self.humanoid("hero_beta", "humanoid_beta.json")
        alpha = self.adapter.bind("hero_alpha", self.definition_ref)
        beta = self.adapter.bind("hero_beta", self.definition_ref)
        alpha_result = self.adapter.evaluate(alpha, 0.25)
        beta_result = self.adapter.evaluate(beta, 0.25)
        self.assertEqual(alpha.action_definition_hash, beta.action_definition_hash)
        self.assertAlmostEqual(
            alpha_result["localTransforms"]["root/pelvis/left_leg"]["rotation"][0],
            0.35,
            places=7,
        )
        self.assertAlmostEqual(
            beta_result["localTransforms"]["root/body/limb_a"]["rotation"][0],
            0.2975,
            places=7,
        )
        self.assertNotEqual(alpha.rig_profile["controlMap"], beta.rig_profile["controlMap"])

    def test_non_humanoid_wheeled_rig_uses_no_humanoid_controls(self):
        self.register_fixture(
            "cart_01",
            "wheeled_cart.json",
            body_plan="wheeled",
            rig_mode="HYBRID_RIG",
            control_map={
                "propulsion_left": "front_drive",
                "propulsion_right": "rear_drive",
            },
        )
        context = self.adapter.bind("cart_01", self.definition_ref)
        result = self.adapter.evaluate(context, 0.25)
        self.assertAlmostEqual(
            result["localTransforms"]["root/chassis/front_wheel"]["rotation"][0],
            0.35,
            places=7,
        )
        self.assertAlmostEqual(
            result["localTransforms"]["root/chassis/rear_wheel"]["rotation"][0],
            0.35,
            places=7,
        )
        self.assertNotIn("pelvis", context.rig_profile["controlMap"])

    def test_seek_repeat_and_reset_do_not_accumulate_pose(self):
        self.humanoid("hero_alpha", "humanoid_alpha.json")
        context = self.adapter.bind("hero_alpha", self.definition_ref)
        first = self.adapter.evaluate(context, 0.25)
        self.adapter.evaluate(context, 0.75)
        repeated = self.adapter.evaluate(context, 0.25)
        self.assertEqual(first["localTransforms"], repeated["localTransforms"])
        reset = self.adapter.reset(context)
        self.assertEqual(
            reset["localTransforms"]["root/pelvis/left_leg"]["rotation"],
            [0.0, 0.0, 0.0],
        )
        again = self.adapter.evaluate(context, 0.25)
        self.assertEqual(first["localTransforms"], again["localTransforms"])

    def test_source_asset_rig_and_action_definition_are_unchanged_by_evaluation(self):
        _, rig_path, asset_path = self.humanoid("hero_alpha", "humanoid_alpha.json")
        action_path = self.root.joinpath(*Path(self.definition_ref).parts)
        before = {
            "asset": asset_path.read_bytes(),
            "rig": rig_path.read_bytes(),
            "action": action_path.read_bytes(),
        }
        context = self.adapter.bind("hero_alpha", self.definition_ref)
        self.adapter.evaluate(context, 0.1)
        self.adapter.evaluate(context, 0.4, {"rate": 1.5, "amplitude": 0.2})
        self.adapter.reset(context)
        after = {
            "asset": asset_path.read_bytes(),
            "rig": rig_path.read_bytes(),
            "action": action_path.read_bytes(),
        }
        self.assertEqual(before, after)

    def test_non_in_place_root_motion_policies_are_rejected(self):
        for policy in ("ROOT_MOTION_INCLUDED", "ROOT_MOTION_SEPARATED"):
            with self.subTest(policy=policy):
                definition = create_walk_action_definition(root_motion_policy=policy)
                reference = self.action_store.write(definition)
                self.register_fixture(
                    f"hero_{policy.lower()}",
                    "humanoid_alpha.json",
                    body_plan="humanoid",
                    rig_mode="PROCEDURAL_RIG",
                    control_map={
                        "propulsion_left": "leg_driver_left",
                        "propulsion_right": "leg_driver_right",
                    },
                    root_motion_policy=policy,
                    action_definition=definition,
                )
                with self.assertRaises(UnsupportedMotionPolicy):
                    self.adapter.bind(f"hero_{policy.lower()}", reference)

    def test_release_invalidates_adapter_context(self):
        self.humanoid("hero_alpha", "humanoid_alpha.json")
        context = self.adapter.bind("hero_alpha", self.definition_ref)
        self.adapter.release(context)
        with self.assertRaises(AdapterBindingError):
            self.adapter.evaluate(context, 0.2)


if __name__ == "__main__":
    unittest.main()
