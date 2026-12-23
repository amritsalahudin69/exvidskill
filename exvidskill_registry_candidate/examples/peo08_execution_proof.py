from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

SCRIPT_PATH = Path(__file__).resolve()
CORE_ROOT = SCRIPT_PATH.parents[1]
PACKAGE_ROOT = next(
    parent
    for parent in (SCRIPT_PATH.parents[2], SCRIPT_PATH.parents[3])
    if (parent / "faceexpretion").is_dir()
)
sys.path.insert(0, str(CORE_ROOT))

from exvidskill_registry import (  # noqa: E402
    ADAPTER_ID,
    ADAPTER_VERSION,
    ActionDefinitionStore,
    ActionSequenceResolver,
    ActionSequenceStore,
    CapabilityResolver,
    CharacterExecutionState,
    CharacterRegistry,
    ReferenceLocalTransformAdapter,
    RigCapabilityStore,
    SelectiveValidationPlanner,
    create_capability_record,
    create_rig_profile,
    create_walk_action_definition,
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_file(path: Path) -> str:
    return sha256(path.read_bytes())


def build_synthetic_character(project: Path, registry: CharacterRegistry) -> dict:
    fixture_path = CORE_ROOT / "fixtures" / "rigs" / "humanoid_alpha.json"
    rig_bytes = fixture_path.read_bytes()
    rig_document = json.loads(rig_bytes)
    rig_path = project / "assets" / "rigs" / "core_alpha.json"
    rig_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(fixture_path, rig_path)
    asset_path = project / "assets" / "characters" / "core_alpha.asset"
    asset_path.parent.mkdir(parents=True, exist_ok=True)
    asset_path.write_bytes(b"synthetic core adapter fixture")
    asset_hash = hash_file(asset_path)
    rig_hash = hash_file(rig_path)

    records = RigCapabilityStore(project)
    rig_profile = create_rig_profile(
        character_id="core_alpha",
        asset_revision="r1",
        asset_source_sha256=asset_hash,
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
        rig_source_ref="assets/rigs/core_alpha.json",
        rig_source_sha256=rig_hash,
    )
    rig_ref = records.write_rig_profile(rig_profile)
    action = create_walk_action_definition()
    action_store = ActionDefinitionStore(project)
    action_ref = action_store.write(action)
    capability = create_capability_record(
        character_id="core_alpha",
        asset_revision="r1",
        asset_source_sha256=asset_hash,
        body_plan="humanoid",
        rig_profile_hash=rig_profile["contentHash"],
        adapter_compatibility=[
            {"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}
        ],
        actions=[
            {
                "actionId": "walk",
                "status": "SUPPORTED",
                "requiredRigControls": [
                    "propulsion_left",
                    "propulsion_right",
                ],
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
    capability_ref = records.write_capability_record(capability)
    registry.register_asset(
        asset_path,
        character_id="core_alpha",
        asset_revision="r1",
        body_plan="humanoid",
        provenance={"source": "synthetic adapter fixture"},
        rig_ref=rig_ref,
        capability_ref=capability_ref,
    )
    return {
        "asset_path": asset_path,
        "asset_hash": asset_hash,
        "rig_path": rig_path,
        "rig_hash": rig_hash,
        "rig_profile": rig_profile,
        "capability": capability,
        "action": action,
        "action_ref": action_ref,
    }


def create_sequence(
    store: ActionSequenceStore,
    action_ref: str,
    asset_hash: str,
    instance_id: str,
    *,
    revision: int = 1,
    shift: float = 0.0,
) -> tuple[str, dict]:
    sequence = store.create(
        sequence_id=f"sequence-{instance_id}",
        sequence_revision=revision,
        character_instance_id=instance_id,
        character_id="core_alpha",
        asset_revision="r1",
        asset_source_sha256=asset_hash,
        start_time_seconds=1.0,
        end_time_seconds=5.0,
        body_cues=[
            {
                "actionRef": action_ref,
                "startTimeSeconds": 1.0 + shift,
                "endTimeSeconds": 2.0 + shift,
                "parameters": {"amplitude": 0.35},
            },
            {
                "actionRef": action_ref,
                "startTimeSeconds": 3.0 + shift,
                "endTimeSeconds": 4.0 + shift,
                "parameters": {"amplitude": 0.2},
            },
        ],
        facial_cues=[],
    )
    return sequence, store.read(sequence)


def main() -> int:
    baseline14 = PACKAGE_ROOT / "faceexpretion" / "14_boy_obby_adventurer_6contract_v3.html"
    if not baseline14.is_file():
        raise FileNotFoundError(f"Missing packaged native reference: {baseline14}")

    with tempfile.TemporaryDirectory(prefix="exvidskill-peo08-") as temp_dir:
        project = Path(temp_dir).resolve()
        (project / "assets" / "characters").mkdir(parents=True)
        registry = CharacterRegistry(project)

        native_asset = project / "assets" / "characters" / "baseline14.html"
        shutil.copyfile(baseline14, native_asset)
        registered_native = registry.register_asset(
            native_asset,
            character_id="baseline14_reference",
            asset_revision="r1",
            body_plan="stylized_biped_html_reference",
            provenance={"source": "packaged original baseline 14 HTML"},
        )
        reused_native = registry.reuse("baseline14_reference", "r1")
        assert registered_native["sourceSha256"] == reused_native["sourceSha256"]
        assert reused_native["sourceSha256"] == hash_file(native_asset)

        core = build_synthetic_character(project, registry)
        capability = CapabilityResolver(registry).resolve(
            "core_alpha",
            "walk",
            adapter_id=ADAPTER_ID,
            adapter_version=ADAPTER_VERSION,
            parameters={"rate": 1.0, "amplitude": 0.35},
        )
        assert capability["status"] == "RESOLVED_DECLARATION"
        assert capability["runtimeVerification"] == "NOT_PROVIDED"

        sequences = ActionSequenceStore(project)
        sequence_ref, sequence = create_sequence(
            sequences, core["action_ref"], core["asset_hash"], "instance-a"
        )
        resolver = ActionSequenceResolver(sequences)
        first_cue = resolver.resolve(sequence_ref, 1.25)
        second_cue = resolver.resolve(sequence_ref, 3.25)
        assert first_cue["activeBodyCue"] is not None
        assert second_cue["activeBodyCue"] is not None
        assert first_cue["actionLocalTimeSeconds"] == 0.25
        assert second_cue["actionLocalTimeSeconds"] == 0.25

        adapter = ReferenceLocalTransformAdapter(registry)
        state_a = CharacterExecutionState.bind(
            adapter,
            sequences,
            sequence_ref,
            character_instance_id="instance-a",
        )
        pose_first = state_a.evaluate(1.25)["transientPose"]
        pose_second = state_a.evaluate(3.25)["transientPose"]
        assert pose_first["root/pelvis/left_leg"]["rotation"][0] == 0.35
        assert pose_second["root/pelvis/left_leg"]["rotation"][0] == 0.2
        assert state_a.seek(1.25)["transientPose"] == pose_first
        state_a.reset()
        assert state_a.evaluate(1.25)["transientPose"] == pose_first

        sequence_b_ref, _ = create_sequence(
            sequences, core["action_ref"], core["asset_hash"], "instance-b"
        )
        state_b = CharacterExecutionState.bind(
            adapter,
            sequences,
            sequence_b_ref,
            character_instance_id="instance-b",
        )
        state_b.evaluate(1.75)
        assert state_a.context_id != state_b.context_id
        assert state_a.seek(1.25)["transientPose"] == pose_first
        state_a.release()
        state_b.release()

        adapter_hash = hash_file(CORE_ROOT / "exvidskill_registry" / "adapter.py")
        bindings = {
            "source_hashes": {
                "character_sha256": core["asset_hash"],
                "rig_sha256": core["rig_hash"],
                "capability_sha256": core["capability"]["contentHash"],
                "action_sha256": core["action"]["contentHash"],
                "adapter_sha256": adapter_hash,
                "sequence_sha256": sequence["contentHash"],
            },
            "revisions": {
                "character": "r1",
                "rig": str(core["rig_profile"]["profileVersion"]),
                "capability": str(core["capability"]["capabilityVersion"]),
                "action": core["action"]["actionVersion"],
                "adapter": ADAPTER_VERSION,
                "sequence": "1",
                "execution": "1",
                "instance": "instance-a",
            },
        }
        sequence_evidence = {
            "scope": "action_sequencing",
            "status": "PASS",
            "evidence_id": "proof-sequence-r1",
            "source_hashes": dict(bindings["source_hashes"]),
            "revisions": dict(bindings["revisions"]),
        }
        state_evidence = {
            **sequence_evidence,
            "scope": "character_state_instance_isolation",
            "evidence_id": "proof-state-r1",
        }
        changed_ref, changed_sequence = create_sequence(
            sequences,
            core["action_ref"],
            core["asset_hash"],
            "instance-a",
            revision=2,
            shift=0.1,
        )
        assert changed_sequence["contentHash"] != sequence["contentHash"]
        changed_bindings = {
            "source_hashes": {
                **bindings["source_hashes"],
                "sequence_sha256": changed_sequence["contentHash"],
            },
            "revisions": {**bindings["revisions"], "sequence": "2"},
        }
        selective_plan = SelectiveValidationPlanner().plan(
            changed_surfaces=["sequence_timing"],
            bindings=changed_bindings,
            evidence=[sequence_evidence, state_evidence],
        )
        assert selective_plan["requiredScopes"] == [
            "action_sequencing",
            "character_state_instance_isolation",
        ]
        assert selective_plan["status"] == "BLOCKED"
        assert changed_ref

        print(
            json.dumps(
                {
                    "nativeReference": {
                        "characterId": "baseline14_reference",
                        "registeredAndReused": True,
                        "sourceSha256": reused_native["sourceSha256"],
                        "rigCapabilityBound": False,
                    },
                    "syntheticCore": {
                        "capabilityResolution": capability["status"],
                        "runtimeVerification": capability["runtimeVerification"],
                        "actionLocalTimes": [
                            first_cue["actionLocalTimeSeconds"],
                            second_cue["actionLocalTimeSeconds"],
                        ],
                        "leftLegRotationRadians": [
                            pose_first["root/pelvis/left_leg"]["rotation"][0],
                            pose_second["root/pelvis/left_leg"]["rotation"][0],
                        ],
                        "seekResetDeterministic": True,
                        "independentInstances": True,
                    },
                    "controlledSequenceChange": {
                        "newSequenceRevision": 2,
                        "selectiveStatus": selective_plan["status"],
                        "requiredScopes": selective_plan["requiredScopes"],
                        "evidenceStatus": {
                            item["scope"]: item["evidenceStatus"]
                            for item in selective_plan["scopes"]
                            if item["obligation"] == "REQUIRED"
                        },
                    },
                    "facialCoreToNativeAdapter": "NOT_PROVIDED",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
