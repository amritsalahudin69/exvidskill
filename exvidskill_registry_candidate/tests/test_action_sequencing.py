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
    ActionSequenceResolver,
    ActionSequenceStore,
    AdapterBindingError,
    CharacterExecutionState,
    CharacterRegistry,
    ReferenceLocalTransformAdapter,
    RegistryError,
    RigCapabilityStore,
    create_capability_record,
    create_rig_profile,
    create_walk_action_definition,
)


FIXTURE_ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "rigs"


class ActionSequencingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "assets" / "characters").mkdir(parents=True)
        (self.root / "assets" / "rigs").mkdir()
        self.registry = CharacterRegistry(self.root)
        self.records = RigCapabilityStore(self.root)
        self.actions = ActionDefinitionStore(self.root)
        self.sequences = ActionSequenceStore(self.root)
        self.adapter = ReferenceLocalTransformAdapter(self.registry)
        definition = create_walk_action_definition()
        self.action_ref = self.actions.write(definition)
        self.character_id = "sequence_hero"
        fixture_bytes = (FIXTURE_ROOT / "humanoid_alpha.json").read_bytes()
        self.rig_ref = "assets/rigs/sequence_hero.json"
        self.rig_path = self.root.joinpath(*Path(self.rig_ref).parts)
        self.rig_path.write_bytes(fixture_bytes)
        self.asset_ref = "assets/characters/sequence_hero.asset"
        self.asset_path = self.root.joinpath(*Path(self.asset_ref).parts)
        self.asset_path.write_bytes(b"synthetic immutable character asset")
        self.asset_hash = hashlib.sha256(self.asset_path.read_bytes()).hexdigest()
        rig_hash = hashlib.sha256(fixture_bytes).hexdigest()
        rig_document = json.loads(fixture_bytes)
        rig_profile = create_rig_profile(
            character_id=self.character_id,
            asset_revision="r1",
            asset_source_sha256=self.asset_hash,
            body_plan="humanoid",
            rig_mode="PROCEDURAL_RIG",
            control_map={
                "propulsion_left": "leg_driver_left",
                "propulsion_right": "leg_driver_right",
            },
            axes=rig_document["axes"],
            units=rig_document["units"],
            origin=rig_document["origin"],
            contact_profile={
                "mode": "grounded",
                "supportPoints": ["left_foot", "right_foot"],
            },
            rig_source_ref=self.rig_ref,
            rig_source_sha256=rig_hash,
        )
        rig_profile_ref = self.records.write_rig_profile(rig_profile)
        capability = create_capability_record(
            character_id=self.character_id,
            asset_revision="r1",
            asset_source_sha256=self.asset_hash,
            body_plan="humanoid",
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=[
                {"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}
            ],
            actions=[
                {
                    "actionId": "walk",
                    "status": "SUPPORTED",
                    "requiredRigControls": ["propulsion_left", "propulsion_right"],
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
                    "rootMotionPolicy": "IN_PLACE",
                }
            ],
        )
        capability_ref = self.records.write_capability_record(capability)
        self.registry.register_asset(
            self.asset_ref,
            character_id=self.character_id,
            asset_revision="r1",
            body_plan="humanoid",
            provenance={"source": "synthetic sequence fixture"},
            rig_ref=rig_profile_ref,
            capability_ref=capability_ref,
        )

    def tearDown(self):
        self.temp.cleanup()

    def create_sequence(
        self,
        instance_id="instance-a",
        *,
        body_cues=None,
        start=1.0,
        end=5.0,
        facial_cues=None,
    ):
        return self.sequences.create(
            sequence_id=f"sequence-{instance_id}",
            sequence_revision=1,
            character_instance_id=instance_id,
            character_id=self.character_id,
            asset_revision="r1",
            asset_source_sha256=self.asset_hash,
            start_time_seconds=start,
            end_time_seconds=end,
            body_cues=body_cues
            or [
                {
                    "actionRef": self.action_ref,
                    "startTimeSeconds": 1.0,
                    "endTimeSeconds": 2.0,
                    "parameters": {"amplitude": 0.35},
                },
                {
                    "actionRef": self.action_ref,
                    "startTimeSeconds": 3.0,
                    "endTimeSeconds": 4.0,
                    "parameters": {"amplitude": 0.2},
                },
            ],
            facial_cues=facial_cues
            if facial_cues is not None
            else [
                {
                    "channel": "expression",
                    "cueId": "focused",
                    "startTimeSeconds": 1.0,
                    "endTimeSeconds": 5.0,
                },
                {
                    "channel": "vowel",
                    "cueId": "A",
                    "startTimeSeconds": 1.5,
                    "endTimeSeconds": 2.5,
                },
            ],
            facial_template_ref="faceexpretion/templates/facial_expression_templates.v1.js",
        )

    def test_action_selection_local_time_boundaries_and_rest_gaps(self):
        sequence_ref = self.create_sequence()
        resolver = ActionSequenceResolver(self.sequences)
        start = resolver.resolve(sequence_ref, 1.0)
        inside = resolver.resolve(sequence_ref, 1.25)
        end_boundary = resolver.resolve(sequence_ref, 2.0)
        next_start = resolver.resolve(sequence_ref, 3.0)

        self.assertEqual(start["activeBodyCue"]["actionRef"], self.action_ref)
        self.assertEqual(start["actionLocalTimeSeconds"], 0.0)
        self.assertAlmostEqual(inside["actionLocalTimeSeconds"], 0.25)
        repeated = resolver.resolve(sequence_ref, 5.25, repeat=True)
        self.assertAlmostEqual(repeated["evaluationTimeSeconds"], 1.25)
        self.assertAlmostEqual(repeated["actionLocalTimeSeconds"], 0.25)
        self.assertIsNone(end_boundary["activeBodyCue"])
        self.assertEqual(end_boundary["gapBehavior"], "REST")
        self.assertEqual(end_boundary["facialCues"]["expression"], "focused")
        self.assertEqual(end_boundary["facialCues"]["vowel"], "A")
        self.assertEqual(next_start["actionLocalTimeSeconds"], 0.0)

        state = CharacterExecutionState.bind(
            self.adapter,
            self.sequences,
            sequence_ref,
            character_instance_id="instance-a",
        )
        gap = state.evaluate(2.0)
        self.assertEqual(gap["activeAction"], "idle")
        self.assertEqual(gap["bodyResult"]["actionId"], "idle")
        self.assertEqual(gap["facialCues"], {"expression": "focused", "vowel": "A"})
        state.release()

    def test_seek_reset_and_repeat_are_deterministic_without_accumulation(self):
        sequence_ref = self.create_sequence()
        state = CharacterExecutionState.bind(
            self.adapter,
            self.sequences,
            sequence_ref,
            character_instance_id="instance-a",
        )
        first = state.evaluate(1.25)
        first_left_rotation = first["transientPose"]["root/pelvis/left_leg"]["rotation"][0]
        self.assertAlmostEqual(first_left_rotation, 0.35, places=7)
        second = state.evaluate(3.25)
        second_left_rotation = second["transientPose"]["root/pelvis/left_leg"]["rotation"][0]
        self.assertAlmostEqual(second_left_rotation, 0.2, places=7)
        sought = state.seek(1.25)
        self.assertEqual(first["transientPose"], sought["transientPose"])
        repeated = state.evaluate(5.25, repeat=True)
        self.assertEqual(first["transientPose"], repeated["transientPose"])
        self.assertEqual(repeated["callerTimeSeconds"], 5.25)
        self.assertEqual(repeated["evaluationTimeSeconds"], 1.25)
        reset = state.reset()
        self.assertEqual(reset["activeAction"], "idle")
        replayed = state.evaluate(1.25)
        self.assertEqual(first["transientPose"], replayed["transientPose"])
        state.release()

    def test_instances_reuse_canonical_revision_without_state_leakage(self):
        sequence_a = self.create_sequence("instance-a")
        sequence_b = self.create_sequence("instance-b")
        state_a = CharacterExecutionState.bind(
            self.adapter, self.sequences, sequence_a, character_instance_id="instance-a"
        )
        state_b = CharacterExecutionState.bind(
            self.adapter, self.sequences, sequence_b, character_instance_id="instance-b"
        )
        pose_a = state_a.evaluate(1.25)["transientPose"]
        pose_b = state_b.evaluate(1.75)["transientPose"]
        self.assertEqual(state_a.sequence["characterId"], state_b.sequence["characterId"])
        self.assertEqual(state_a.sequence["assetRevision"], state_b.sequence["assetRevision"])
        self.assertNotEqual(state_a.context_id, state_b.context_id)
        self.assertNotEqual(pose_a, pose_b)
        self.assertEqual(pose_a, state_a.seek(1.25)["transientPose"])
        state_a.release()
        self.assertEqual(pose_b, state_b.seek(1.75)["transientPose"])
        state_b.release()

    def test_invalid_durations_and_overlapping_body_cues_are_rejected(self):
        with self.assertRaises(RegistryError):
            self.create_sequence(
                body_cues=[
                    {
                        "actionRef": self.action_ref,
                        "startTimeSeconds": 1.0,
                        "endTimeSeconds": 1.0,
                        "parameters": {},
                    }
                ]
            )
        with self.assertRaises(RegistryError):
            self.create_sequence(
                body_cues=[
                    {
                        "actionRef": self.action_ref,
                        "startTimeSeconds": 1.0,
                        "endTimeSeconds": 3.0,
                        "parameters": {},
                    },
                    {
                        "actionRef": self.action_ref,
                        "startTimeSeconds": 2.5,
                        "endTimeSeconds": 4.0,
                        "parameters": {},
                    },
                ]
            )
        with self.assertRaises(RegistryError):
            self.create_sequence(start=2.0, end=2.0)

    def test_facial_channels_overlap_body_independently_but_same_channel_is_rejected(self):
        reference = self.create_sequence()
        resolved = ActionSequenceResolver(self.sequences).resolve(reference, 1.75)
        self.assertEqual(resolved["activeBodyCue"]["actionRef"], self.action_ref)
        self.assertEqual(resolved["facialCues"], {"expression": "focused", "vowel": "A"})

        with self.assertRaises(RegistryError):
            self.create_sequence(
                "overlap-facial",
                facial_cues=[
                    {
                        "channel": "expression",
                        "cueId": "focused",
                        "startTimeSeconds": 1.0,
                        "endTimeSeconds": 3.0,
                    },
                    {
                        "channel": "expression",
                        "cueId": "happy",
                        "startTimeSeconds": 2.5,
                        "endTimeSeconds": 4.0,
                    },
                ],
            )

    def test_instance_binding_stale_action_reference_and_release_are_rejected(self):
        sequence_ref = self.create_sequence()
        with self.assertRaises(AdapterBindingError):
            CharacterExecutionState.bind(
                self.adapter,
                self.sequences,
                sequence_ref,
                character_instance_id="another-instance",
            )

        state = CharacterExecutionState.bind(
            self.adapter,
            self.sequences,
            sequence_ref,
            character_instance_id="instance-a",
        )
        state.release()
        with self.assertRaises(AdapterBindingError):
            state.evaluate(1.5)

        action_path = self.root.joinpath(*Path(self.action_ref).parts)
        action_record = json.loads(action_path.read_text(encoding="utf-8"))
        action_record["actionVersion"] = "stale"
        action_path.write_text(json.dumps(action_record), encoding="utf-8")
        with self.assertRaises(RegistryError):
            self.sequences.read(sequence_ref)

    def test_source_asset_and_rig_are_unchanged_by_sequence_evaluation(self):
        sequence_ref = self.create_sequence()
        before = (self.asset_path.read_bytes(), self.rig_path.read_bytes())
        state = CharacterExecutionState.bind(
            self.adapter,
            self.sequences,
            sequence_ref,
            character_instance_id="instance-a",
        )
        state.evaluate(1.25)
        state.seek(3.25)
        state.reset()
        state.release()
        self.assertEqual(before, (self.asset_path.read_bytes(), self.rig_path.read_bytes()))


if __name__ == "__main__":
    unittest.main()
