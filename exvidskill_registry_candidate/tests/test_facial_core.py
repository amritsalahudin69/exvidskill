from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exvidskill_registry import (
    ADAPTER_ID,
    ADAPTER_VERSION,
    EXPRESSION_LIBRARY,
    LEGACY_EXPRESSION_IDS,
    SEMANTIC_EXPRESSION_IDS,
    VISEME_IDS,
    VISEME_LIBRARY,
    VISEME_LIBRARY_VERSION,
    ActionDefinitionStore,
    AdapterBindingError,
    CharacterRegistry,
    FacialCapabilityResolver,
    FacialProfileStore,
    ReferenceLocalTransformAdapter,
    RigCapabilityStore,
    create_capability_record,
    create_facial_profile,
    create_rig_profile,
    create_walk_action_definition,
    capability_definition_hash,
    expression_definition_hash,
    get_viseme_definition,
    viseme_definition_hash,
    validate_facial_profile,
    list_viseme_definitions,
)
from exvidskill_registry.profiles import _record_hash
from exvidskill_registry.registry import RegistryError

FIXTURE_ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "rigs"

_FACIAL_TARGETS = {
    "facial_reference_alpha.json": {
        "brow_lift": "alpha_brow",
        "eye_open": "alpha_eye",
        "cheek_raise": "alpha_cheek",
        "mouth_curve": "alpha_smile",
        "mouth_aperture": "alpha_aperture",
        "blink_close": "alpha_lid",
        "gaze_x": "alpha_gaze_horizontal",
        "gaze_y": "alpha_gaze_vertical",
    },
    "facial_reference_beta.json": {
        "brow_lift": "beta_brow_pitch",
        "eye_open": "beta_eye_aperture",
        "cheek_raise": "beta_cheek_roll",
        "mouth_curve": "beta_lip_curve",
        "mouth_aperture": "beta_mouth_height",
        "blink_close": "beta_lid_closure",
        "gaze_x": "beta_eye_horizontal",
        "gaze_y": "beta_eye_vertical",
    },
}

_FACIAL_SCALES = {
    "facial_reference_alpha.json": {
        "brow_lift": 0.35,
        "eye_open": 0.25,
        "cheek_raise": 0.30,
        "mouth_curve": 0.40,
        "mouth_aperture": 0.30,
        "blink_close": 0.50,
        "gaze_x": 0.25,
        "gaze_y": 0.20,
    },
    "facial_reference_beta.json": {
        "brow_lift": -0.50,
        "eye_open": 0.45,
        "cheek_raise": 0.18,
        "mouth_curve": -0.22,
        "mouth_aperture": 0.40,
        "blink_close": -0.70,
        "gaze_x": -0.40,
        "gaze_y": 0.35,
    },
}

_LEGACY_MAPPING_OVERRIDES = {
    "facial_reference_alpha.json": {
        "cool_smile": (0.03, 0.04, 0.20, 0.32, 0.00),
        "adventurous": (0.32, 0.38, 0.10, 0.34, 0.06),
        "happy": (0.16, 0.34, 0.60, 0.75, 0.05),
        "focused": (-0.20, -0.33, -0.02, 0.01, 0.00),
        "surprised": (0.50, 0.75, 0.00, 0.01, 0.70),
        "panicked": (0.60, 0.85, -0.15, -0.30, 0.65),
    },
    "facial_reference_beta.json": {
        "cool_smile": (-0.02, 0.06, 0.18, 0.28, 0.01),
        "adventurous": (0.26, 0.44, 0.08, 0.30, 0.10),
        "happy": (0.22, 0.40, 0.64, 0.82, 0.08),
        "focused": (-0.28, -0.26, 0.01, -0.04, -0.02),
        "surprised": (0.58, 0.82, 0.02, -0.02, 0.76),
        "panicked": (0.70, 0.90, -0.10, -0.26, 0.80),
    },
}


class FacialCoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "assets" / "characters").mkdir(parents=True)
        (self.root / "assets" / "rigs").mkdir()
        self.registry = CharacterRegistry(self.root)
        self.records = RigCapabilityStore(self.root)
        self.facial_profiles = FacialProfileStore(self.root)
        self.action_store = ActionDefinitionStore(self.root)
        self.action_ref = self.action_store.write(create_walk_action_definition())
        self.adapter = ReferenceLocalTransformAdapter(self.registry)

    def tearDown(self):
        self.temp.cleanup()

    def register_character(
        self,
        character_id: str,
        fixture_name: str = "facial_reference_alpha.json",
        *,
        include_face: bool = True,
        include_gaze: bool = True,
        adapter_compatibility: list[dict[str, list[str]]] | None = None,
        profile_asset_hash: str | None = None,
        speech_capable: bool = False,
        supported_visemes: list[str] | None = None,
    ) -> dict:
        fixture_bytes = (FIXTURE_ROOT / fixture_name).read_bytes()
        rig_ref = f"assets/rigs/{character_id}.json"
        rig_path = self.root.joinpath(*Path(rig_ref).parts)
        rig_path.write_bytes(fixture_bytes)
        rig_doc = json.loads(fixture_bytes)

        asset_ref = f"assets/characters/{character_id}.asset"
        asset_path = self.root.joinpath(*Path(asset_ref).parts)
        asset_path.write_bytes(f"synthetic facial asset {character_id}".encode())
        asset_hash = hashlib.sha256(asset_path.read_bytes()).hexdigest()
        rig_hash = hashlib.sha256(fixture_bytes).hexdigest()
        body_control_map = (
            {
                "propulsion_left": "alpha_stride_a",
                "propulsion_right": "alpha_stride_b",
            }
            if fixture_name == "facial_reference_alpha.json"
            else {
                "propulsion_left": "beta_left_stride",
                "propulsion_right": "beta_right_stride",
            }
        )
        rig_profile = create_rig_profile(
            character_id=character_id,
            asset_revision="r1",
            asset_source_sha256=asset_hash,
            body_plan="synthetic_actor",
            rig_mode="PROCEDURAL_RIG",
            control_map=body_control_map,
            axes=rig_doc["axes"],
            units=rig_doc["units"],
            origin=rig_doc["origin"],
            contact_profile=None,
            rig_source_ref=rig_ref,
            rig_source_sha256=rig_hash,
        )
        rig_profile_ref = self.records.write_rig_profile(rig_profile)

        facial_profile_ref = None
        facial_profile = None
        if include_face:
            raw_targets = dict(_FACIAL_TARGETS[fixture_name])
            scales = _FACIAL_SCALES[fixture_name]
            if not include_gaze:
                raw_targets.pop("gaze_x")
                raw_targets.pop("gaze_y")
            controls = {
                semantic_id: {
                    "rigControlId": raw_targets[semantic_id],
                    "owner": (
                        "emotion"
                        if semantic_id
                        in {
                            "brow_lift",
                            "eye_open",
                            "cheek_raise",
                            "mouth_curve",
                            "mouth_aperture",
                        }
                        else "blink"
                        if semantic_id == "blink_close"
                        else "gaze"
                    ),
                    "neutralValue": 0.0,
                    "minValue": -1.0,
                    "maxValue": 1.0,
                    "scale": scales[semantic_id],
                }
                for semantic_id in raw_targets
            }
            channel_status = {
                "emotion": "SUPPORTED",
                "blink": "SUPPORTED",
                "gaze": "SUPPORTED" if include_gaze else "UNSUPPORTED",
                "speech": "SUPPORTED" if speech_capable else "UNSUPPORTED",
            }
            expression_mappings = {}
            for expression_id, definition in EXPRESSION_LIBRARY.items():
                mapping = {"definitionHash": definition.definition_hash}
                if expression_id in LEGACY_EXPRESSION_IDS:
                    mapping["controlDeltas"] = dict(
                        zip(
                            ("brow_lift", "eye_open", "cheek_raise", "mouth_curve", "mouth_aperture"),
                            _LEGACY_MAPPING_OVERRIDES[fixture_name][expression_id],
                        )
                    )
                expression_mappings[expression_id] = mapping
            viseme_values = {
                "REST": (0.0, 0.0),
                "A": (0.80, 0.35),
                "I": (-0.50, -0.25),
                "U": (-0.60, 0.60),
                "E": (0.20, 0.15),
                "E_PEPET": (0.40, 0.05),
                "O": (-0.10, 0.45),
                "MBP": (0.10, -0.60),
                "FV": (0.45, -0.40),
                "SZ": (0.30, 0.20),
                "TDLN": (-0.25, -0.30),
            }
            supported = (
                list(VISEME_IDS)
                if supported_visemes is None
                else list(supported_visemes)
            )
            viseme_mappings = {
                viseme_id: {
                    "definitionHash": viseme_definition_hash(viseme_id),
                    "controlValues": dict(
                        zip(
                            ("mouth_curve", "mouth_aperture"),
                            viseme_values[viseme_id],
                        )
                    ),
                    "requiredControls": [
                        "mouth_curve",
                        "mouth_aperture",
                    ],
                    "approximation": (
                        None
                        if viseme_id == "REST"
                        else "synthetic numeric fixture mapping; not visual evidence"
                    ),
                    "evidenceRefs": [],
                }
                for viseme_id in supported
            } if speech_capable else {}
            facial_profile = create_facial_profile(
                character_id=character_id,
                asset_revision="r1",
                asset_source_sha256=profile_asset_hash or asset_hash,
                body_plan="synthetic_actor",
                rig_profile_hash=rig_profile["contentHash"],
                adapter_compatibility=adapter_compatibility
                or [{"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}],
                channel_status=channel_status,
                controls=controls,
                expression_mappings=expression_mappings,
                speech_control_mask=[
                    raw_targets["mouth_curve"],
                    raw_targets["mouth_aperture"],
                ],
                evidence_refs=[],
                supported_visemes=supported if speech_capable else None,
                required_speech_controls=(
                    ["mouth_curve", "mouth_aperture"] if speech_capable else None
                ),
                neutral_mouth_pose=(
                    {"mouth_curve": 0.0, "mouth_aperture": 0.0}
                    if speech_capable
                    else None
                ),
                viseme_mappings=viseme_mappings,
            )
            facial_profile_ref = self.facial_profiles.write(facial_profile)

        action = {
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
        capability = create_capability_record(
            character_id=character_id,
            asset_revision="r1",
            asset_source_sha256=asset_hash,
            body_plan="synthetic_actor",
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=[
                {"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}
            ],
            actions=[action],
            facial_profile_ref=facial_profile_ref,
        )
        capability_ref = self.records.write_capability_record(capability)
        self.registry.register_asset(
            asset_ref,
            character_id=character_id,
            asset_revision="r1",
            body_plan="synthetic_actor",
            provenance={"source": "synthetic facial fixture"},
            rig_ref=rig_profile_ref,
            capability_ref=capability_ref,
        )
        context = self.adapter.bind(character_id, self.action_ref)
        return {
            "context": context,
            "assetPath": asset_path,
            "rigPath": rig_path,
            "rigProfile": rig_profile,
            "facialProfile": facial_profile,
            "facialProfileRef": facial_profile_ref,
            "capability": capability,
        }

    def test_library_has_24_semantics_neutral_and_distinct_legacy_definitions(self):
        self.assertEqual(len(SEMANTIC_EXPRESSION_IDS), 24)
        self.assertEqual(len(set(SEMANTIC_EXPRESSION_IDS)), 24)
        self.assertTrue(set(LEGACY_EXPRESSION_IDS).issubset(EXPRESSION_LIBRARY))
        self.assertEqual(len(EXPRESSION_LIBRARY), 29)
        self.assertNotEqual(
            expression_definition_hash("cool_smile"),
            expression_definition_hash("adventurous"),
        )
        self.assertNotEqual(
            expression_definition_hash("happy"),
            expression_definition_hash("joyful"),
        )
        for definition in EXPRESSION_LIBRARY.values():
            for value in dict(definition.control_deltas).values():
                self.assertGreaterEqual(value, -1.0)
                self.assertLessEqual(value, 1.0)

    def test_viseme_library_has_eleven_versioned_hashed_semantics(self):
        self.assertEqual(VISEME_LIBRARY_VERSION, "1.0.0")
        self.assertEqual(set(VISEME_IDS), set(VISEME_LIBRARY))
        self.assertEqual(len(list_viseme_definitions()), 11)
        self.assertNotEqual(
            get_viseme_definition("E").definition_hash,
            get_viseme_definition("E_PEPET").definition_hash,
        )
        self.assertEqual(
            get_viseme_definition("A").definition_hash,
            viseme_definition_hash("A"),
        )
        self.assertEqual(
            get_viseme_definition("E_PEPET").indicative_phonetic_class,
            "indicative Indonesian schwa class; not text-to-phoneme conversion",
        )

    def test_speech_mapping_reuses_one_action_on_distinct_rigs(self):
        alpha = self.register_character(
            "speech_alpha",
            "facial_reference_alpha.json",
            speech_capable=True,
        )
        beta = self.register_character(
            "speech_beta",
            "facial_reference_beta.json",
            speech_capable=True,
        )
        cue = {
            "startTime": 0.0,
            "endTime": 1.0,
            "visemeId": "A",
            "transition": {
                "inSeconds": 0.0,
                "outSeconds": 0.0,
                "easing": "linear",
            },
        }
        alpha_result = self.adapter.evaluate_facial(
            alpha["context"], 0.5, expression_id="joyful", speech_cues=[cue]
        )
        beta_result = self.adapter.evaluate_facial(
            beta["context"], 0.5, expression_id="joyful", speech_cues=[cue]
        )
        self.assertEqual(alpha_result["activeVisemeId"], "A")
        self.assertEqual(beta_result["activeVisemeId"], "A")
        self.assertEqual(alpha_result["runtimeVerification"], "NOT_PROVIDED")
        self.assertEqual(beta_result["runtimeVerification"], "NOT_PROVIDED")
        self.assertNotEqual(
            alpha_result["localControls"]["mouth_curve"],
            beta_result["localControls"]["mouth_curve"],
        )
        vowel_visemes = ("A", "I", "U", "E", "E_PEPET", "O")
        numeric_poses = []
        for viseme_id in vowel_visemes:
            result = self.adapter.evaluate_facial(
                alpha["context"],
                0.5,
                speech_cues=[
                    {
                        **cue,
                        "visemeId": viseme_id,
                    }
                ],
            )
            numeric_poses.append(
                (
                    result["localControls"]["mouth_curve"],
                    result["localControls"]["mouth_aperture"],
                )
            )
        self.assertEqual(len(set(numeric_poses)), 6)

    def test_speech_transition_boundaries_seek_and_repeat_are_deterministic(self):
        registered = self.register_character(
            "speech_transition", speech_capable=True
        )
        context = registered["context"]
        cues = [
            {
                "startTime": 1.0,
                "endTime": 3.0,
                "visemeId": "A",
                "transition": {
                    "inSeconds": 0.5,
                    "outSeconds": 0.5,
                    "easing": "linear",
                },
            }
        ]
        before = self.adapter.evaluate_facial(
            context, 0.99, speech_cues=cues
        )
        start = self.adapter.evaluate_facial(context, 1.0, speech_cues=cues)
        middle_in = self.adapter.evaluate_facial(
            context, 1.25, speech_cues=cues
        )
        full = self.adapter.evaluate_facial(context, 1.5, speech_cues=cues)
        middle_out = self.adapter.evaluate_facial(
            context, 2.75, speech_cues=cues
        )
        end = self.adapter.evaluate_facial(context, 3.0, speech_cues=cues)
        repeated = self.adapter.evaluate_facial(
            context, 1.25, speech_cues=cues
        )
        self.assertIsNone(before["activeVisemeId"])
        self.assertEqual(start["speechWeight"], 0.0)
        self.assertEqual(middle_in["speechWeight"], 0.5)
        self.assertEqual(full["speechWeight"], 1.0)
        self.assertEqual(middle_out["speechWeight"], 0.5)
        self.assertIsNone(end["activeVisemeId"])
        self.assertEqual(middle_in, repeated)
        self.adapter.reset(context)
        reset_pose = self.adapter.evaluate_facial(
            context, 1.25, speech_cues=None
        )
        self.assertEqual(reset_pose["localControls"]["mouth_curve"], 0.0)

    def test_sample_cue_sequences_are_accepted_by_the_reference_adapter(self):
        registered = self.register_character(
            "speech_sample_sequences", speech_capable=True
        )
        sample_path = (
            Path(__file__).resolve().parents[1]
            / "fixtures"
            / "speech"
            / "sample_viseme_cues.json"
        )
        sample = json.loads(sample_path.read_text(encoding="utf-8"))
        self.assertEqual(sample["libraryVersion"], VISEME_LIBRARY_VERSION)
        for sequence in sample["sequences"]:
            cues = sequence["cues"]
            cue = cues[0]
            time_seconds = (cue["startTime"] + cue["endTime"]) / 2
            result = self.adapter.evaluate_facial(
                registered["context"], time_seconds, speech_cues=cues
            )
            self.assertEqual(result["activeVisemeId"], cue["visemeId"])

    def test_explicit_rest_overrides_emotional_mouth_but_absent_speech_does_not(self):
        registered = self.register_character(
            "speech_rest", speech_capable=True
        )
        context = registered["context"]
        absent = self.adapter.evaluate_facial(
            context, 0.5, expression_id="joyful", speech_cues=None
        )
        empty = self.adapter.evaluate_facial(
            context, 0.5, expression_id="joyful", speech_cues=[]
        )
        rest = self.adapter.evaluate_facial(
            context,
            0.5,
            expression_id="joyful",
            speech_cues=[
                {
                    "startTime": 0.0,
                    "endTime": 1.0,
                    "visemeId": "REST",
                    "transition": {
                        "inSeconds": 0.0,
                        "outSeconds": 0.0,
                        "easing": "linear",
                    },
                }
            ],
        )
        self.assertFalse(absent["speechRequestPresent"])
        self.assertTrue(empty["speechRequestPresent"])
        self.assertEqual(
            absent["localControls"]["mouth_curve"],
            empty["localControls"]["mouth_curve"],
        )
        self.assertNotEqual(
            absent["localControls"]["mouth_curve"],
            rest["localControls"]["mouth_curve"],
        )
        self.assertEqual(rest["localControls"]["mouth_curve"], 0.0)
        self.assertEqual(
            absent["localControls"]["brow_lift"],
            rest["localControls"]["brow_lift"],
        )

    def test_speech_composes_with_blink_gaze_and_preserves_body_and_sources(self):
        registered = self.register_character(
            "speech_channels", speech_capable=True
        )
        context = registered["context"]
        body_path = "root/body/left_drive"
        body = self.adapter.evaluate(context, 0.2)
        asset_hash = hashlib.sha256(registered["assetPath"].read_bytes()).hexdigest()
        rig_hash = hashlib.sha256(registered["rigPath"].read_bytes()).hexdigest()
        result = self.adapter.evaluate_facial(
            context,
            0.2,
            expression_id="joyful",
            blink={"startTime": 0.0, "durationSeconds": 0.4},
            gaze={"x": 0.4, "y": -0.2},
            speech_cues=[
                {
                    "startTime": 0.0,
                    "endTime": 1.0,
                    "visemeId": "I",
                    "transition": {
                        "inSeconds": 0.0,
                        "outSeconds": 0.0,
                        "easing": "linear",
                    },
                }
            ],
        )
        self.assertEqual(result["blinkClosure"], 1.0)
        self.assertEqual(result["gaze"], {"x": 0.4, "y": -0.2})
        self.assertNotEqual(result["localControls"]["mouth_curve"], 0.0)
        self.assertEqual(
            result["localTransforms"][body_path],
            body["localTransforms"][body_path],
        )
        self.assertEqual(
            hashlib.sha256(registered["assetPath"].read_bytes()).hexdigest(),
            asset_hash,
        )
        self.assertEqual(
            hashlib.sha256(registered["rigPath"].read_bytes()).hexdigest(),
            rig_hash,
        )

    def test_overlapping_invalid_and_unsupported_speech_requests_are_rejected(self):
        registered = self.register_character(
            "speech_invalid", speech_capable=True
        )
        cue = {
            "startTime": 0.0,
            "endTime": 1.0,
            "visemeId": "A",
            "transition": {
                "inSeconds": 0.0,
                "outSeconds": 0.0,
                "easing": "linear",
            },
        }
        with self.assertRaisesRegex(AdapterBindingError, "Overlapping speech cues"):
            self.adapter.evaluate_facial(
                registered["context"],
                0.5,
                speech_cues=[
                    cue,
                    {**cue, "startTime": 0.5, "endTime": 1.5},
                ],
            )
        with self.assertRaisesRegex(AdapterBindingError, "intensity must be"):
            self.adapter.evaluate_facial(
                registered["context"],
                0.5,
                speech_cues=[{**cue, "intensity": 1.1}],
            )
        with self.assertRaisesRegex(AdapterBindingError, "transition durations"):
            self.adapter.evaluate_facial(
                registered["context"],
                0.5,
                speech_cues=[
                    {
                        **cue,
                        "transition": {
                            "inSeconds": 0.7,
                            "outSeconds": 0.7,
                            "easing": "linear",
                        },
                    }
                ],
            )
        with self.assertRaisesRegex(AdapterBindingError, "Unsupported speech transition easing"):
            self.adapter.evaluate_facial(
                registered["context"],
                0.5,
                speech_cues=[
                    {
                        **cue,
                        "transition": {
                            "inSeconds": 0.0,
                            "outSeconds": 0.0,
                            "easing": [],
                        },
                    }
                ],
            )
        limited = self.register_character(
            "speech_limited",
            speech_capable=True,
            supported_visemes=["REST", "A"],
        )
        with self.assertRaisesRegex(AdapterBindingError, "Unsupported viseme"):
            self.adapter.evaluate_facial(
                limited["context"],
                0.5,
                speech_cues=[{**cue, "visemeId": "FV"}],
            )

    def test_speech_mask_missing_control_and_stale_mapping_are_rejected(self):
        registered = self.register_character(
            "speech_profile_validation", speech_capable=True
        )
        invalid_mask = json.loads(json.dumps(registered["facialProfile"]))
        invalid_mask["speechControlMask"].remove(
            invalid_mask["controls"]["mouth_curve"]["rigControlId"]
        )
        invalid_mask["contentHash"] = ""
        with self.assertRaisesRegex(RegistryError, "absent from speechControlMask"):
            validate_facial_profile(invalid_mask)
        invalid_hash = json.loads(json.dumps(registered["facialProfile"]))
        invalid_hash["visemeMappings"]["A"]["definitionHash"] = "0" * 64
        invalid_hash["contentHash"] = ""
        with self.assertRaisesRegex(RegistryError, "Viseme definition hash mismatch"):
            validate_facial_profile(invalid_hash)
        invalid_control = json.loads(json.dumps(registered["facialProfile"]))
        invalid_control["requiredSpeechControls"].append("brow_lift")
        invalid_control["contentHash"] = ""
        with self.assertRaisesRegex(RegistryError, "non-mouth"):
            validate_facial_profile(invalid_control)
        partial_mapping = json.loads(json.dumps(registered["facialProfile"]))
        partial_mapping["visemeMappings"]["A"]["requiredControls"] = [
            "mouth_curve"
        ]
        partial_mapping["visemeMappings"]["A"]["controlValues"] = {
            "mouth_curve": 0.8
        }
        partial_mapping["visemeMappings"]["A"]["approximation"] = None
        partial_mapping["contentHash"] = ""
        with self.assertRaisesRegex(RegistryError, "must declare its approximation"):
            validate_facial_profile(partial_mapping)

    def test_speechless_profile_keeps_body_and_expression_and_rejects_speech(self):
        registered = self.register_character("speech_not_supported")
        expression = self.adapter.evaluate_facial(
            registered["context"], 0.25, expression_id="joyful"
        )
        self.assertNotEqual(expression["localControls"]["mouth_curve"], 0.0)
        self.assertEqual(self.adapter.evaluate(registered["context"], 0.25)["actionId"], "walk")
        with self.assertRaisesRegex(AdapterBindingError, "Unsupported facial channel: speech"):
            self.adapter.evaluate_facial(
                registered["context"],
                0.25,
                speech_cues=[
                    {
                        "startTime": 0.0,
                        "endTime": 1.0,
                        "visemeId": "A",
                        "transition": {
                            "inSeconds": 0.0,
                            "outSeconds": 0.0,
                            "easing": "linear",
                        },
                    }
                ],
            )

    def test_legacy_v1_facial_profile_remains_valid(self):
        registered = self.register_character("speech_legacy_profile")
        legacy = json.loads(json.dumps(registered["facialProfile"]))
        for key in (
            "visemeLibraryVersion",
            "supportedVisemes",
            "requiredSpeechControls",
            "neutralMouthPose",
            "visemeMappings",
        ):
            legacy.pop(key)
        legacy["recordSchemaVersion"] = 1
        legacy["contentHash"] = _record_hash(legacy, {"contentHash"})
        self.assertEqual(validate_facial_profile(legacy), legacy)
        reference = self.facial_profiles.write(legacy)
        self.assertEqual(self.facial_profiles.read(reference), legacy)

    def test_rig_source_change_invalidates_bound_speech_profile(self):
        registered = self.register_character(
            "speech_stale_rig", speech_capable=True
        )
        original = registered["rigPath"].read_bytes()
        registered["rigPath"].write_bytes(original + b" ")
        resolution = FacialCapabilityResolver(self.registry).resolve(
            "speech_stale_rig",
            adapter_id=ADAPTER_ID,
            adapter_version=ADAPTER_VERSION,
        )
        self.assertEqual(resolution["status"], "STALE_RIG_SOURCE")
        with self.assertRaisesRegex(AdapterBindingError, "STALE_RIG_SOURCE"):
            self.adapter.evaluate_facial(
                registered["context"],
                0.5,
                speech_cues=[
                    {
                        "startTime": 0.0,
                        "endTime": 1.0,
                        "visemeId": "A",
                        "transition": {
                            "inSeconds": 0.0,
                            "outSeconds": 0.0,
                            "easing": "linear",
                        },
                    }
                ],
            )

    def test_profiles_resolve_and_reuse_expression_on_distinct_mappings(self):
        alpha = self.register_character(
            "facial_alpha", "facial_reference_alpha.json"
        )
        beta = self.register_character(
            "facial_beta", "facial_reference_beta.json"
        )
        resolver = FacialCapabilityResolver(self.registry)
        for character_id in ("facial_alpha", "facial_beta"):
            result = resolver.resolve(
                character_id,
                adapter_id=ADAPTER_ID,
                adapter_version=ADAPTER_VERSION,
            )
            self.assertEqual(result["status"], "RESOLVED_DECLARATION")
            self.assertEqual(result["runtimeVerification"], "NOT_PROVIDED")

        alpha_result = self.adapter.evaluate_facial(
            alpha["context"], 0.25, expression_id="joyful", intensity=0.8
        )
        beta_result = self.adapter.evaluate_facial(
            beta["context"], 0.25, expression_id="joyful", intensity=0.8
        )
        self.assertEqual(alpha_result["status"], "EVALUATED")
        self.assertEqual(beta_result["status"], "EVALUATED")
        self.assertAlmostEqual(
            alpha_result["localControls"]["mouth_curve"], 0.8 * 0.72 * 0.40
        )
        self.assertAlmostEqual(
            beta_result["localControls"]["mouth_curve"], 0.8 * 0.72 * -0.22
        )
        self.assertNotEqual(
            alpha_result["localControls"]["mouth_curve"],
            beta_result["localControls"]["mouth_curve"],
        )
        self.assertEqual(
            alpha["facialProfile"]["expressionMappings"]["joyful"],
            beta["facialProfile"]["expressionMappings"]["joyful"],
        )
        self.assertNotEqual(
            alpha["facialProfile"]["expressionMappings"]["cool_smile"]["controlDeltas"],
            beta["facialProfile"]["expressionMappings"]["cool_smile"]["controlDeltas"],
        )
        self.assertNotEqual(
            alpha["facialProfile"]["controls"]["mouth_curve"]["rigControlId"],
            beta["facialProfile"]["controls"]["mouth_curve"]["rigControlId"],
        )

    def test_neutral_reset_and_body_motion_are_preserved(self):
        registered = self.register_character("facial_body_preservation")
        context = registered["context"]
        body_before = self.adapter.evaluate(context, 0.25)
        body_path = "root/body/left_drive"
        body_transform_before = body_before["localTransforms"][body_path]
        before_asset_hash = hashlib.sha256(registered["assetPath"].read_bytes()).hexdigest()
        before_rig_hash = hashlib.sha256(registered["rigPath"].read_bytes()).hexdigest()

        expressed = self.adapter.evaluate_facial(
            context, 0.25, expression_id="delighted", intensity=1.0
        )
        self.assertEqual(
            expressed["localTransforms"][body_path], body_transform_before
        )
        self.assertNotEqual(expressed["localControls"]["mouth_curve"], 0.0)

        neutral = self.adapter.evaluate_facial(
            context, 0.25, expression_id="neutral"
        )
        self.assertEqual(neutral["localControls"]["mouth_curve"], 0.0)
        self.assertEqual(neutral["localControls"]["blink_close"], 0.0)
        self.assertEqual(neutral["localControls"]["gaze_x"], 0.0)
        self.assertEqual(
            neutral["localTransforms"][body_path], body_transform_before
        )
        self.assertEqual(
            hashlib.sha256(registered["assetPath"].read_bytes()).hexdigest(),
            before_asset_hash,
        )
        self.assertEqual(
            hashlib.sha256(registered["rigPath"].read_bytes()).hexdigest(),
            before_rig_hash,
        )

    def test_intensity_bounds_and_zero_intensity(self):
        registered = self.register_character("facial_intensity")
        context = registered["context"]
        zero = self.adapter.evaluate_facial(
            context, 0.5, expression_id="joyful", intensity=0.0
        )
        full = self.adapter.evaluate_facial(
            context, 0.5, expression_id="joyful", intensity=1.0
        )
        self.assertEqual(zero["localControls"]["mouth_curve"], 0.0)
        self.assertAlmostEqual(full["localControls"]["mouth_curve"], 0.72 * 0.40)
        for invalid in (-0.01, 1.01, True):
            with self.subTest(intensity=invalid):
                with self.assertRaisesRegex(AdapterBindingError, "intensity"):
                    self.adapter.evaluate_facial(
                        context, 0.5, expression_id="joyful", intensity=invalid
                    )

    def test_transition_is_deterministic_and_seek_safe(self):
        registered = self.register_character("facial_transition")
        context = registered["context"]
        transition = {
            "fromExpressionId": "sad",
            "startTime": 1.0,
            "durationSeconds": 2.0,
            "easing": "smoothstep",
        }
        before = self.adapter.evaluate_facial(
            context, 0.0, expression_id="joyful", transition=transition
        )
        middle = self.adapter.evaluate_facial(
            context, 2.0, expression_id="joyful", transition=transition
        )
        repeated = self.adapter.evaluate_facial(
            context, 2.0, expression_id="joyful", transition=transition
        )
        end = self.adapter.evaluate_facial(
            context, 3.0, expression_id="joyful", transition=transition
        )
        self.assertEqual(before["transitionWeight"], 0.0)
        self.assertEqual(middle["transitionWeight"], 0.5)
        self.assertEqual(middle, repeated)
        self.assertEqual(end["transitionWeight"], 1.0)
        self.assertNotEqual(
            before["localControls"]["mouth_curve"],
            end["localControls"]["mouth_curve"],
        )

    def test_blink_and_gaze_are_independent_channels(self):
        registered = self.register_character("facial_channels")
        context = registered["context"]
        expression = self.adapter.evaluate_facial(
            context, 0.2, expression_id="focused"
        )
        composed = self.adapter.evaluate_facial(
            context,
            0.2,
            expression_id="focused",
            blink={"startTime": 0.0, "durationSeconds": 0.4},
            gaze={"x": 0.6, "y": -0.25},
        )
        self.assertEqual(composed["blinkClosure"], 1.0)
        self.assertEqual(composed["gaze"], {"x": 0.6, "y": -0.25})
        self.assertEqual(
            expression["localControls"]["eye_open"],
            composed["localControls"]["eye_open"],
        )
        self.assertEqual(
            composed["localControls"]["blink_close"],
            0.5,
        )
        self.assertAlmostEqual(composed["localControls"]["gaze_x"], 0.6 * 0.25)
        self.assertAlmostEqual(composed["localControls"]["gaze_y"], -0.25 * 0.20)

    def test_gaze_transition_supports_seek_and_clamps_to_profile_ranges(self):
        registered = self.register_character("facial_gaze_transition")
        request = {
            "x": 1.0,
            "y": -1.0,
            "fromX": -1.0,
            "fromY": 1.0,
            "startTime": 0.0,
            "durationSeconds": 2.0,
            "easing": "linear",
        }
        middle = self.adapter.evaluate_facial(
            registered["context"], 1.0, gaze=request
        )
        repeated = self.adapter.evaluate_facial(
            registered["context"], 1.0, gaze=request
        )
        self.assertEqual(middle, repeated)
        self.assertEqual(middle["gaze"], {"x": 0.0, "y": 0.0})
        with self.assertRaisesRegex(AdapterBindingError, "gaze x and y must be"):
            self.adapter.evaluate_facial(
                registered["context"], 1.0, gaze={"x": 1.01, "y": 0.0}
            )

    def test_unsupported_gaze_is_explicit_and_does_not_block_body(self):
        registered = self.register_character(
            "facial_without_gaze", include_gaze=False
        )
        with self.assertRaisesRegex(AdapterBindingError, "Unsupported facial channel: gaze"):
            self.adapter.evaluate_facial(
                registered["context"], 0.5, gaze={"x": 0.2, "y": 0.1}
            )
        body = self.adapter.evaluate(registered["context"], 0.25)
        self.assertEqual(body["actionId"], "walk")
        self.assertEqual(body["rootMotionPolicy"], "IN_PLACE")

    def test_missing_profile_keeps_body_only_character_usable(self):
        registered = self.register_character(
            "facial_none", include_face=False
        )
        body = self.adapter.evaluate(registered["context"], 0.25)
        self.assertEqual(body["actionId"], "walk")
        with self.assertRaisesRegex(
            AdapterBindingError, "MISSING_FACIAL_PROFILE"
        ):
            self.adapter.evaluate_facial(
                registered["context"], 0.25, expression_id="joyful"
            )
        resolution = FacialCapabilityResolver(self.registry).resolve(
            "facial_none", adapter_id=ADAPTER_ID, adapter_version=ADAPTER_VERSION
        )
        self.assertEqual(resolution["status"], "MISSING_FACIAL_PROFILE")

    def test_stale_asset_binding_is_rejected(self):
        registered = self.register_character(
            "facial_stale", profile_asset_hash="0" * 64
        )
        resolution = FacialCapabilityResolver(self.registry).resolve(
            "facial_stale", adapter_id=ADAPTER_ID, adapter_version=ADAPTER_VERSION
        )
        self.assertEqual(resolution["status"], "STALE_FACIAL_PROFILE")
        with self.assertRaisesRegex(AdapterBindingError, "STALE_FACIAL_PROFILE"):
            self.adapter.evaluate_facial(
                registered["context"], 0.25, expression_id="happy"
            )

    def test_incompatible_adapter_is_rejected(self):
        registered = self.register_character(
            "facial_adapter_mismatch",
            adapter_compatibility=[
                {"adapterId": "another.adapter", "versions": ["9.0"]}
            ],
        )
        resolution = FacialCapabilityResolver(self.registry).resolve(
            "facial_adapter_mismatch",
            adapter_id=ADAPTER_ID,
            adapter_version=ADAPTER_VERSION,
        )
        self.assertEqual(resolution["status"], "INCOMPATIBLE_ADAPTER")
        with self.assertRaisesRegex(AdapterBindingError, "INCOMPATIBLE_ADAPTER"):
            self.adapter.evaluate_facial(
                registered["context"], 0.25, expression_id="happy"
            )

    def test_profile_store_is_hash_bound_and_rejects_tampering(self):
        registered = self.register_character("facial_tamper")
        profile_path = self.root.joinpath(
            *Path(registered["facialProfileRef"]).parts
        )
        original = json.loads(profile_path.read_text(encoding="utf-8"))
        original["profileVersion"] = 2
        profile_path.write_text(json.dumps(original), encoding="utf-8")
        resolution = FacialCapabilityResolver(self.registry).resolve(
            "facial_tamper", adapter_id=ADAPTER_ID, adapter_version=ADAPTER_VERSION
        )
        self.assertEqual(resolution["status"], "INVALID_FACIAL_PROFILE")
        with self.assertRaisesRegex(AdapterBindingError, "INVALID_FACIAL_PROFILE"):
            self.adapter.evaluate_facial(
                registered["context"], 0.25, expression_id="happy"
            )

    def test_profile_rejects_unresolved_control_overlap(self):
        registered = self.register_character("facial_overlap")
        profile = registered["facialProfile"]
        invalid = json.loads(json.dumps(profile))
        invalid["controls"]["gaze_x"]["rigControlId"] = (
            invalid["controls"]["gaze_y"]["rigControlId"]
        )
        invalid["contentHash"] = ""
        with self.assertRaisesRegex(
            RegistryError, "distinct rig controls"
        ):
            validate_facial_profile(invalid)

    def test_profile_rejects_stale_expression_definition_mapping(self):
        registered = self.register_character("facial_expression_hash")
        invalid = json.loads(json.dumps(registered["facialProfile"]))
        invalid["expressionMappings"]["joyful"]["definitionHash"] = "0" * 64
        invalid["contentHash"] = ""
        with self.assertRaisesRegex(RegistryError, "definition hash mismatch"):
            validate_facial_profile(invalid)

    def test_optional_facial_reference_does_not_change_body_action_definition_hash(self):
        registered = self.register_character("facial_hash_compatibility")
        with_face = registered["capability"]
        without_face = dict(with_face)
        without_face.pop("facialProfileRef")
        self.assertEqual(
            capability_definition_hash(with_face),
            capability_definition_hash(without_face),
        )


if __name__ == "__main__":
    unittest.main()
