"""Optional renderer-independent facial profiles and headless composition."""
from __future__ import annotations

import copy
import math
from pathlib import Path, PurePosixPath
from typing import Any

from .expression_library import (
    EXPRESSION_CONTROL_IDS,
    EXPRESSION_LIBRARY,
    LEGACY_EXPRESSION_IDS,
    NEUTRAL_EXPRESSION_ID,
    expression_definition_hash,
    get_expression_definition,
)
from .profiles import (
    RigCapabilityStore,
    _canonical_bytes,
    _hash_file,
    _positive_version,
    _record_hash,
    _valid_hash,
    validate_capability_record,
    validate_rig_profile,
)
from .registry import (
    CharacterRegistry,
    RegistryError,
    _nonempty,
    _validate_id,
    _validate_portable_ref,
)
from .viseme_library import (
    VISEME_LIBRARY,
    VISEME_LIBRARY_VERSION,
    viseme_definition_hash,
)

FACIAL_PROFILE_SCHEMA_VERSION = 2
_FACIAL_PROFILE_V1_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "profileVersion",
    "characterId",
    "assetRevision",
    "assetSourceSha256",
    "bodyPlan",
    "rigProfileHash",
    "adapterCompatibility",
    "channelStatus",
    "controls",
    "expressionMappings",
    "speechControlMask",
    "evidenceRefs",
    "contentHash",
}
_FACIAL_PROFILE_EXTENSION_KEYS = {
    "visemeLibraryVersion",
    "supportedVisemes",
    "requiredSpeechControls",
    "neutralMouthPose",
    "visemeMappings",
}
_FACIAL_PROFILE_KEYS = _FACIAL_PROFILE_V1_KEYS | _FACIAL_PROFILE_EXTENSION_KEYS
_CHANNELS = {"emotion", "blink", "gaze", "speech"}
_CHANNEL_STATUSES = {"SUPPORTED", "UNSUPPORTED", "NOT_APPLICABLE"}
_OWNER_BY_CONTROL = {
    **{key: "emotion" for key in EXPRESSION_CONTROL_IDS},
    "blink_close": "blink",
    "gaze_x": "gaze",
    "gaze_y": "gaze",
}
_SPEECH_CONTROL_IDS = {"mouth_curve", "mouth_aperture"}
_TRANSFORM_CHANNELS = {
    "rotation.x": 0,
    "rotation.y": 1,
    "rotation.z": 2,
}
_ADAPTER_DECLARATION_KEYS = {"adapterId", "versions"}
_CONTROL_KEYS = {
    "rigControlId",
    "owner",
    "neutralValue",
    "minValue",
    "maxValue",
    "scale",
}
_EASING_NAMES = {"linear", "smoothstep", "ease_in_out_quad"}


def _finite_number(value: Any, label: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        raise RegistryError(f"{label} must be a finite number")
    return float(value)


def _validate_control_map(controls: Any) -> dict[str, Any]:
    if not isinstance(controls, dict):
        raise RegistryError("controls must be an object")
    seen_targets: set[str] = set()
    for semantic_id, control in controls.items():
        if semantic_id not in _OWNER_BY_CONTROL:
            raise RegistryError(f"Unsupported facial semantic control: {semantic_id}")
        if not isinstance(control, dict) or set(control) != _CONTROL_KEYS:
            raise RegistryError(f"Invalid facial control mapping: {semantic_id}")
        _nonempty(control["rigControlId"], f"controls.{semantic_id}.rigControlId")
        expected_owner = _OWNER_BY_CONTROL[semantic_id]
        if control["owner"] != expected_owner:
            raise RegistryError(
                f"controls.{semantic_id}.owner must be {expected_owner}"
            )
        if control["rigControlId"] in seen_targets:
            raise RegistryError("Facial semantic controls must map to distinct rig controls")
        seen_targets.add(control["rigControlId"])
        neutral = _finite_number(
            control["neutralValue"], f"controls.{semantic_id}.neutralValue"
        )
        minimum = _finite_number(
            control["minValue"], f"controls.{semantic_id}.minValue"
        )
        maximum = _finite_number(
            control["maxValue"], f"controls.{semantic_id}.maxValue"
        )
        scale = _finite_number(control["scale"], f"controls.{semantic_id}.scale")
        if minimum > neutral or neutral > maximum or minimum >= maximum:
            raise RegistryError(f"Invalid control range for {semantic_id}")
        if scale == 0:
            raise RegistryError(f"controls.{semantic_id}.scale must be non-zero")
    return controls


def _validate_adapters(adapters: Any) -> list[dict[str, Any]]:
    if not isinstance(adapters, list) or not adapters:
        raise RegistryError("adapterCompatibility must be a non-empty list")
    seen: set[str] = set()
    for declaration in adapters:
        if not isinstance(declaration, dict) or set(declaration) != _ADAPTER_DECLARATION_KEYS:
            raise RegistryError("Invalid facial adapter compatibility declaration")
        adapter_id = _nonempty(declaration["adapterId"], "adapterId")
        if adapter_id in seen:
            raise RegistryError(f"Duplicate facial adapter declaration: {adapter_id}")
        seen.add(adapter_id)
        versions = declaration["versions"]
        if not isinstance(versions, list) or not versions:
            raise RegistryError("Facial adapter versions must be a non-empty list")
        clean = [_nonempty(version, "adapter version") for version in versions]
        if len(set(clean)) != len(clean):
            raise RegistryError(f"Duplicate facial adapter version: {adapter_id}")
    return adapters


def _validate_expression_mappings(
    mappings: Any, controls: dict[str, Any], emotion_status: str
) -> dict[str, dict[str, Any]]:
    if not isinstance(mappings, dict):
        raise RegistryError("expressionMappings must be an object")
    if emotion_status != "SUPPORTED" and mappings:
        raise RegistryError("Unsupported emotion channel cannot declare expression mappings")
    for expression_id, mapping in mappings.items():
        if expression_id not in EXPRESSION_LIBRARY:
            raise RegistryError(f"Unknown expression mapping: {expression_id}")
        if not isinstance(mapping, dict) or frozenset(mapping) not in {
            frozenset({"definitionHash"}),
            frozenset({"definitionHash", "controlDeltas"}),
        }:
            raise RegistryError(f"Invalid expression mapping record: {expression_id}")
        if _valid_hash(
            mapping["definitionHash"], f"expressionMappings.{expression_id}.definitionHash"
        ) != (
            expression_definition_hash(expression_id)
        ):
            raise RegistryError(
                f"Expression definition hash mismatch for {expression_id}"
            )
        definition = get_expression_definition(expression_id)
        if expression_id in LEGACY_EXPRESSION_IDS and "controlDeltas" not in mapping:
            raise RegistryError(
                f"Legacy expression {expression_id} needs an explicit character mapping"
            )
        if "controlDeltas" in mapping:
            if expression_id not in LEGACY_EXPRESSION_IDS:
                raise RegistryError(
                    f"Only legacy expressions may override semantic control deltas: {expression_id}"
                )
            deltas = mapping["controlDeltas"]
            if not isinstance(deltas, dict) or set(deltas) != set(EXPRESSION_CONTROL_IDS):
                raise RegistryError(
                    f"Legacy expression {expression_id} must map all semantic controls"
                )
            for semantic_control, value in deltas.items():
                numeric = _finite_number(
                    value,
                    f"expressionMappings.{expression_id}.controlDeltas.{semantic_control}",
                )
                if not -1.0 <= numeric <= 1.0:
                    raise RegistryError(
                        f"Legacy expression {expression_id} delta is outside [-1, 1]"
                    )
        else:
            deltas = dict(definition.control_deltas)
        for semantic_control, semantic_value in deltas.items():
            control = controls.get(semantic_control)
            if control is None or control["owner"] != "emotion":
                raise RegistryError(
                    f"Expression {expression_id} requires unsupported control "
                    f"{semantic_control}"
                )
            local_value = (
                control["neutralValue"]
                + semantic_value * control["scale"]
            )
            if local_value < control["minValue"] or local_value > control["maxValue"]:
                raise RegistryError(
                    f"Expression {expression_id} exceeds range for {semantic_control}"
                )
    if emotion_status == "SUPPORTED" and NEUTRAL_EXPRESSION_ID not in mappings:
        raise RegistryError("Supported emotion channel must map the neutral baseline")
    return mappings


def _validate_evidence_refs(references: Any, label: str) -> list[dict[str, str]]:
    if not isinstance(references, list):
        raise RegistryError(f"{label} must be a list")
    for reference in references:
        if not isinstance(reference, dict) or set(reference) != {"recordRef", "recordHash"}:
            raise RegistryError(f"{label} entries need recordRef and recordHash")
        _validate_portable_ref(reference["recordRef"], f"{label}.recordRef")
        _valid_hash(reference["recordHash"], f"{label}.recordHash")
    return references


def _validate_viseme_mappings(
    *,
    library_version: Any,
    supported_visemes: Any,
    required_controls: Any,
    neutral_mouth_pose: Any,
    mappings: Any,
    controls: dict[str, Any],
    speech_status: str,
    speech_control_mask: list[str],
) -> None:
    _nonempty(library_version, "visemeLibraryVersion")
    if not isinstance(supported_visemes, list):
        raise RegistryError("supportedVisemes must be a list")
    clean_visemes = [_nonempty(item, "supportedVisemes entry") for item in supported_visemes]
    if len(set(clean_visemes)) != len(clean_visemes):
        raise RegistryError("supportedVisemes contains duplicates")
    if any(viseme_id not in VISEME_LIBRARY for viseme_id in clean_visemes):
        raise RegistryError("supportedVisemes contains an unknown viseme")
    if not isinstance(required_controls, list):
        raise RegistryError("requiredSpeechControls must be a list")
    clean_required = [
        _nonempty(item, "requiredSpeechControls entry") for item in required_controls
    ]
    if len(set(clean_required)) != len(clean_required):
        raise RegistryError("requiredSpeechControls contains duplicates")
    if any(control_id not in _SPEECH_CONTROL_IDS for control_id in clean_required):
        raise RegistryError("requiredSpeechControls contains a non-mouth or unsupported control")
    if not isinstance(neutral_mouth_pose, dict):
        raise RegistryError("neutralMouthPose must be an object")
    neutral_values: dict[str, float] = {}
    for control_id, value in neutral_mouth_pose.items():
        if control_id not in EXPRESSION_CONTROL_IDS:
            raise RegistryError(f"Unknown neutral mouth control: {control_id}")
        numeric = _finite_number(value, f"neutralMouthPose.{control_id}")
        if not -1.0 <= numeric <= 1.0:
            raise RegistryError(f"neutralMouthPose.{control_id} must be in [-1, 1]")
        neutral_values[control_id] = numeric
    if not isinstance(mappings, dict):
        raise RegistryError("visemeMappings must be an object")

    if speech_status != "SUPPORTED":
        if clean_visemes or clean_required or neutral_values or mappings:
            raise RegistryError("Unsupported speech channel cannot declare viseme mappings")
        return
    if library_version != VISEME_LIBRARY_VERSION:
        raise RegistryError(
            f"Unsupported viseme library version: {library_version}"
        )
    if not clean_visemes or "REST" not in clean_visemes:
        raise RegistryError("Supported speech channel must include REST")
    if set(clean_visemes) != set(mappings):
        raise RegistryError("supportedVisemes must match visemeMappings")
    if not clean_required or set(neutral_values) != set(clean_required):
        raise RegistryError(
            "neutralMouthPose must declare every required speech control"
        )

    mask = set(speech_control_mask)
    for control_id in clean_required:
        control = controls.get(control_id)
        if (
            control is None
            or control["owner"] != "emotion"
            or control["rigControlId"] not in mask
        ):
            raise RegistryError(
                f"Required speech control {control_id} is absent from speechControlMask"
            )
        local_neutral = (
            control["neutralValue"] + neutral_values[control_id] * control["scale"]
        )
        if not control["minValue"] <= local_neutral <= control["maxValue"]:
            raise RegistryError(
                f"neutralMouthPose.{control_id} exceeds the mapped control range"
            )

    mapping_keys = {
        "definitionHash",
        "controlValues",
        "requiredControls",
        "approximation",
        "evidenceRefs",
    }
    for viseme_id, mapping in mappings.items():
        if viseme_id not in VISEME_LIBRARY:
            raise RegistryError(f"Unknown viseme mapping: {viseme_id}")
        if not isinstance(mapping, dict) or set(mapping) != mapping_keys:
            raise RegistryError(f"Invalid viseme mapping record: {viseme_id}")
        if _valid_hash(
            mapping["definitionHash"], f"visemeMappings.{viseme_id}.definitionHash"
        ) != viseme_definition_hash(viseme_id):
            raise RegistryError(f"Viseme definition hash mismatch: {viseme_id}")
        viseme_controls = mapping["requiredControls"]
        if not isinstance(viseme_controls, list):
            raise RegistryError(f"{viseme_id}.requiredControls must be a list")
        clean_viseme_controls = [
            _nonempty(item, f"{viseme_id}.requiredControls entry")
            for item in viseme_controls
        ]
        if (
            not clean_viseme_controls
            or len(set(clean_viseme_controls)) != len(clean_viseme_controls)
            or not set(clean_viseme_controls).issubset(clean_required)
        ):
            raise RegistryError(f"Invalid required controls for viseme {viseme_id}")
        values = mapping["controlValues"]
        if not isinstance(values, dict) or set(values) != set(clean_viseme_controls):
            raise RegistryError(
                f"{viseme_id}.controlValues must match its requiredControls"
            )
        for control_id, value in values.items():
            numeric = _finite_number(
                value, f"visemeMappings.{viseme_id}.controlValues.{control_id}"
            )
            if not -1.0 <= numeric <= 1.0:
                raise RegistryError(
                    f"{viseme_id}.{control_id} must be in [-1, 1]"
                )
            control = controls[control_id]
            local_value = control["neutralValue"] + numeric * control["scale"]
            if local_value < control["minValue"] or local_value > control["maxValue"]:
                raise RegistryError(
                    f"Viseme {viseme_id} exceeds range for {control_id}"
                )
        approximation = mapping["approximation"]
        if approximation is not None:
            _nonempty(approximation, f"{viseme_id}.approximation")
        elif set(clean_viseme_controls) != set(clean_required):
            raise RegistryError(
                f"Partial viseme mapping {viseme_id} must declare its approximation"
            )
        _validate_evidence_refs(
            mapping["evidenceRefs"], f"visemeMappings.{viseme_id}.evidenceRefs"
        )
    rest = mappings["REST"]
    if (
        set(rest["requiredControls"]) != set(clean_required)
        or rest["controlValues"] != neutral_values
    ):
        raise RegistryError("REST mapping must equal the declared neutralMouthPose")


def _validate_facial_profile_fields(
    record: Any, *, check_hash: bool
) -> dict[str, Any]:
    if not isinstance(record, dict) or frozenset(record) not in {
        frozenset(_FACIAL_PROFILE_V1_KEYS),
        frozenset(_FACIAL_PROFILE_KEYS),
    }:
        raise RegistryError("Invalid facial capability profile fields")
    schema_version = record["recordSchemaVersion"]
    if (
        isinstance(schema_version, bool)
        or not isinstance(schema_version, int)
        or (schema_version == 1 and set(record) != _FACIAL_PROFILE_V1_KEYS)
        or (schema_version == 2 and set(record) != _FACIAL_PROFILE_KEYS)
        or schema_version not in {1, FACIAL_PROFILE_SCHEMA_VERSION}
    ):
        raise RegistryError("Unsupported facial capability profile schema version")
    if record["recordType"] != "EXVID_FACIAL_CAPABILITY_PROFILE":
        raise RegistryError("Invalid facial capability profile recordType")
    _positive_version(record["profileVersion"], "profileVersion")
    _validate_id(record["characterId"])
    _nonempty(record["assetRevision"], "assetRevision")
    _valid_hash(record["assetSourceSha256"], "assetSourceSha256")
    _nonempty(record["bodyPlan"], "bodyPlan")
    _valid_hash(record["rigProfileHash"], "rigProfileHash")

    status = record["channelStatus"]
    if not isinstance(status, dict) or set(status) != _CHANNELS:
        raise RegistryError("channelStatus must declare emotion, blink, gaze, and speech")
    for channel, value in status.items():
        if not isinstance(value, str) or value not in _CHANNEL_STATUSES:
            raise RegistryError(f"Invalid channel status for {channel}: {value}")
    if schema_version == 1 and status["speech"] == "SUPPORTED":
        raise RegistryError("Legacy facial profiles cannot declare speech support")

    controls = _validate_control_map(record["controls"])
    mappings = _validate_expression_mappings(
        record["expressionMappings"], controls, status["emotion"]
    )
    if status["blink"] == "SUPPORTED":
        blink_control = controls.get("blink_close")
        if blink_control is None or blink_control["owner"] != "blink":
            raise RegistryError("Supported blink channel needs blink_close control")
        blink_end = blink_control["neutralValue"] + blink_control["scale"]
        if not (
            blink_control["minValue"]
            <= min(blink_control["neutralValue"], blink_end)
            <= max(blink_control["neutralValue"], blink_end)
            <= blink_control["maxValue"]
        ):
            raise RegistryError("blink_close range does not cover [0, 1]")
    elif "blink_close" in controls:
        raise RegistryError("Unsupported blink channel cannot declare blink_close")
    gaze_declared = {"gaze_x", "gaze_y"} & set(controls)
    if status["gaze"] == "SUPPORTED":
        if gaze_declared != {"gaze_x", "gaze_y"}:
            raise RegistryError("Supported gaze channel needs gaze_x and gaze_y controls")
        for semantic_id in ("gaze_x", "gaze_y"):
            control = controls[semantic_id]
            endpoints = (
                control["neutralValue"] - control["scale"],
                control["neutralValue"] + control["scale"],
            )
            if min(endpoints) < control["minValue"] or max(endpoints) > control["maxValue"]:
                raise RegistryError(
                    f"{semantic_id} range does not cover normalized gaze [-1, 1]"
                )
    elif gaze_declared:
        raise RegistryError("Unsupported gaze channel cannot declare gaze controls")

    adapters = _validate_adapters(record["adapterCompatibility"])
    mask = record["speechControlMask"]
    if not isinstance(mask, list):
        raise RegistryError("speechControlMask must be a list")
    clean_mask = [_nonempty(control, "speech control mask entry") for control in mask]
    if len(set(clean_mask)) != len(clean_mask):
        raise RegistryError("speechControlMask contains duplicates")
    _validate_evidence_refs(record["evidenceRefs"], "evidenceRefs")
    if schema_version == 2:
        _validate_viseme_mappings(
            library_version=record["visemeLibraryVersion"],
            supported_visemes=record["supportedVisemes"],
            required_controls=record["requiredSpeechControls"],
            neutral_mouth_pose=record["neutralMouthPose"],
            mappings=record["visemeMappings"],
            controls=controls,
            speech_status=status["speech"],
            speech_control_mask=clean_mask,
        )

    _canonical_bytes(record)
    if check_hash and _valid_hash(record["contentHash"], "contentHash") != _record_hash(
        record, {"contentHash"}
    ):
        raise RegistryError("Facial capability profile contentHash mismatch")
    return record


def create_facial_profile(
    *,
    character_id: str,
    asset_revision: str,
    asset_source_sha256: str,
    body_plan: str,
    rig_profile_hash: str,
    adapter_compatibility: list[dict[str, Any]],
    channel_status: dict[str, str],
    controls: dict[str, dict[str, Any]],
    expression_mappings: dict[str, dict[str, Any]],
    speech_control_mask: list[str] | None = None,
    evidence_refs: list[dict[str, str]] | None = None,
    profile_version: int = 1,
    supported_visemes: list[str] | None = None,
    required_speech_controls: list[str] | None = None,
    neutral_mouth_pose: dict[str, float] | None = None,
    viseme_mappings: dict[str, dict[str, Any]] | None = None,
    viseme_library_version: str = VISEME_LIBRARY_VERSION,
) -> dict[str, Any]:
    """Create a hash-bound facial profile declaration; it does not certify conformance."""
    record = {
        "recordType": "EXVID_FACIAL_CAPABILITY_PROFILE",
        "recordSchemaVersion": FACIAL_PROFILE_SCHEMA_VERSION,
        "profileVersion": _positive_version(profile_version, "profileVersion"),
        "characterId": _validate_id(character_id),
        "assetRevision": _nonempty(asset_revision, "assetRevision"),
        "assetSourceSha256": _valid_hash(asset_source_sha256, "assetSourceSha256"),
        "bodyPlan": _nonempty(body_plan, "bodyPlan"),
        "rigProfileHash": _valid_hash(rig_profile_hash, "rigProfileHash"),
        "adapterCompatibility": copy.deepcopy(adapter_compatibility),
        "channelStatus": copy.deepcopy(channel_status),
        "controls": copy.deepcopy(controls),
        "expressionMappings": copy.deepcopy(expression_mappings),
        "speechControlMask": list(speech_control_mask or []),
        "evidenceRefs": copy.deepcopy(evidence_refs or []),
        "visemeLibraryVersion": viseme_library_version,
        "supportedVisemes": list(supported_visemes or []),
        "requiredSpeechControls": list(required_speech_controls or []),
        "neutralMouthPose": copy.deepcopy(neutral_mouth_pose or {}),
        "visemeMappings": copy.deepcopy(viseme_mappings or {}),
        "contentHash": "",
    }
    _validate_facial_profile_fields(record, check_hash=False)
    record["contentHash"] = _record_hash(record, {"contentHash"})
    return record


def validate_facial_profile(record: Any) -> dict[str, Any]:
    return _validate_facial_profile_fields(record, check_hash=True)


class FacialProfileStore:
    """Hash-addressed facial profiles stored in the existing project namespace."""

    def __init__(self, project_root: str | Path):
        self.records = RigCapabilityStore(project_root)

    def write(self, record: dict[str, Any]) -> str:
        profile = validate_facial_profile(record)
        return self.records._write_hashed_record(
            "facial-profiles", profile["contentHash"], profile
        )

    def read(self, reference: str) -> dict[str, Any]:
        clean_ref, _ = self.records.resolve_file(reference)
        record = validate_facial_profile(self.records.read_record(clean_ref))
        expected = PurePosixPath(
            ".exvidskill", "facial-profiles", f"{record['contentHash']}.json"
        ).as_posix()
        if clean_ref != expected:
            raise RegistryError("Facial profile reference does not match its content hash")
        return record


class FacialCapabilityResolver:
    """Resolve optional facial declarations separately from body-action resolution."""

    def __init__(self, registry: CharacterRegistry):
        self.registry = registry
        self.records = RigCapabilityStore(registry.project_root)
        self.facial_profiles = FacialProfileStore(registry.project_root)

    def resolve(
        self,
        character_id: str,
        *,
        adapter_id: str,
        adapter_version: str,
        revision: str | None = None,
    ) -> dict[str, Any]:
        character = self.registry.resolve(character_id, revision)
        base = {
            "characterId": character["characterId"],
            "assetRevision": character["assetRevision"],
            "assetSourceSha256": character["sourceSha256"],
            "declaration": "UNKNOWN",
            "structuralCompatibility": "NOT_CHECKED",
            "runtimeVerification": "NOT_PROVIDED",
            "reusable": False,
            "facialProfileRef": None,
            "facialProfileHash": None,
        }
        if character["sourceStatus"] != "CURRENT":
            return self._failure(base, "STALE_ASSET_SOURCE", character["sourceStatus"])
        if not character["rigRef"]:
            return self._failure(base, "MISSING_RIG_PROFILE", "No rig profile is registered.")
        if not character["capabilityRef"]:
            return self._failure(
                base, "MISSING_CAPABILITY_RECORD", "No capability record is registered."
            )
        try:
            rig_profile = validate_rig_profile(
                self.records.read_record(character["rigRef"])
            )
            capability = validate_capability_record(
                self.records.read_record(character["capabilityRef"])
            )
        except FileNotFoundError as exc:
            return self._failure(base, "MISSING_PROFILE_RECORD", str(exc))
        except RegistryError as exc:
            return self._failure(base, "INVALID_PROFILE_RECORD", str(exc))
        if not self._character_binding_matches(rig_profile, character):
            return self._failure(
                base, "STALE_RIG_PROFILE", "Rig profile does not match the asset revision."
            )
        if not self._character_binding_matches(capability, character):
            return self._failure(
                base,
                "STALE_CAPABILITY_RECORD",
                "Capability record does not match the asset revision.",
            )
        if capability["rigProfileHash"] != rig_profile["contentHash"]:
            return self._failure(
                base,
                "STALE_CAPABILITY_RECORD",
                "Capability record references a different rig profile.",
            )
        profile_ref = capability.get("facialProfileRef")
        if profile_ref is None:
            return self._failure(
                {**base, "rigProfileHash": rig_profile["contentHash"]},
                "MISSING_FACIAL_PROFILE",
                "This character has no optional facial profile.",
            )
        base = {
            **base,
            "rigProfileHash": rig_profile["contentHash"],
            "facialProfileRef": profile_ref,
        }
        try:
            profile = self.facial_profiles.read(profile_ref)
        except FileNotFoundError:
            return self._failure(base, "MISSING_FACIAL_PROFILE", profile_ref)
        except RegistryError as exc:
            return self._failure(base, "INVALID_FACIAL_PROFILE", str(exc))
        base["facialProfileHash"] = profile["contentHash"]
        if not self._character_binding_matches(profile, character) or (
            profile["rigProfileHash"] != rig_profile["contentHash"]
        ):
            return self._failure(
                base,
                "STALE_FACIAL_PROFILE",
                "Facial profile identity, asset hash, revision, or rig hash does not match.",
            )
        if profile["profileVersion"] != 1:
            return self._failure(
                base,
                "UNSUPPORTED_FACIAL_PROFILE_VERSION",
                f"Facial profile version {profile['profileVersion']} is not supported.",
            )
        if not any(
            declaration["adapterId"] == adapter_id
            and adapter_version in declaration["versions"]
            for declaration in profile["adapterCompatibility"]
        ):
            return self._failure(
                base,
                "INCOMPATIBLE_ADAPTER",
                f"{adapter_id}@{adapter_version} is not declared compatible.",
            )
        rig_ref = rig_profile.get("rigSourceRef")
        rig_hash = rig_profile.get("rigSourceSha256")
        if rig_ref is None or rig_hash is None:
            return self._failure(
                base,
                "MISSING_EXECUTABLE_RIG_SOURCE",
                "Facial evaluation needs a hash-bound executable rig source.",
            )
        try:
            _, rig_path = self.records.resolve_file(rig_ref)
            if _hash_file(rig_path) != rig_hash:
                return self._failure(
                    base, "STALE_RIG_SOURCE", "Executable rig source hash changed."
                )
            rig_document = self.records.read_record(rig_ref)
        except FileNotFoundError:
            return self._failure(base, "MISSING_RIG_SOURCE", rig_ref)
        except RegistryError as exc:
            return self._failure(base, "INVALID_RIG_SOURCE", str(exc))
        target_error = self._validate_targets(
            rig_document, rig_profile, profile
        )
        if target_error:
            return self._failure(base, "INCOMPATIBLE_FACIAL_PROFILE", target_error)
        return {
            **base,
            "status": "RESOLVED_DECLARATION",
            "declaration": "SUPPORTED",
            "structuralCompatibility": "COMPATIBLE",
            "runtimeVerification": "NOT_PROVIDED",
            "reusable": True,
            "profile": profile,
            "rigProfile": rig_profile,
            "capabilityRecord": capability,
            "rigDocument": rig_document,
        }

    @staticmethod
    def _character_binding_matches(
        record: dict[str, Any], character: dict[str, Any]
    ) -> bool:
        return all(
            record.get(key) == expected
            for key, expected in (
                ("characterId", character["characterId"]),
                ("assetRevision", character["assetRevision"]),
                ("assetSourceSha256", character["sourceSha256"]),
                ("bodyPlan", character["bodyPlan"]),
            )
        )

    @staticmethod
    def _validate_targets(
        rig: dict[str, Any], rig_profile: dict[str, Any], profile: dict[str, Any]
    ) -> str | None:
        if not isinstance(rig, dict) or not isinstance(rig.get("nodes"), dict):
            return "Executable rig source has no node hierarchy."
        if any(
            rig.get(key) != rig_profile[key]
            for key in ("bodyPlan", "rigMode", "axes", "units", "origin")
        ):
            return "Executable rig metadata does not match the rig profile."
        nodes = rig["nodes"]
        raw_controls = rig.get("controls")
        if not isinstance(raw_controls, dict):
            return "Executable rig source has no control map."
        body_targets = set(rig_profile["controlMap"].values())
        occupied_channels: set[tuple[str, str]] = set()
        for target_id in body_targets:
            target = raw_controls.get(target_id)
            if not isinstance(target, dict):
                return f"Rig profile references missing body control {target_id}."
            node_path, channel = target.get("nodePath"), target.get("channel")
            if (
                not isinstance(node_path, str)
                or node_path not in nodes
                or not isinstance(channel, str)
                or channel not in _TRANSFORM_CHANNELS
            ):
                return f"Body control {target_id} has an unsupported rig target."
            occupied_channels.add((node_path, channel))
        for semantic_id, declaration in profile["controls"].items():
            target_id = declaration["rigControlId"]
            if target_id in body_targets:
                return f"Facial control {semantic_id} overlaps a body action control."
            target = raw_controls.get(target_id)
            if not isinstance(target, dict):
                return f"Facial control {semantic_id} targets missing rig control {target_id}."
            node_path = target.get("nodePath")
            channel = target.get("channel")
            if (
                not isinstance(node_path, str)
                or node_path not in nodes
                or not isinstance(channel, str)
                or channel not in _TRANSFORM_CHANNELS
            ):
                return f"Facial control {semantic_id} has an unsupported target."
            physical_target = (node_path, channel)
            if physical_target in occupied_channels:
                return f"Facial control {semantic_id} overlaps another active control."
            occupied_channels.add(physical_target)
            if not isinstance(nodes[node_path], dict):
                return f"Facial control {semantic_id} targets an invalid rig node."
            transform = nodes[node_path].get("localTransform")
            rotation = transform.get("rotation") if isinstance(transform, dict) else None
            index = _TRANSFORM_CHANNELS[channel]
            if (
                not isinstance(rotation, list)
                or len(rotation) != 3
                or isinstance(rotation[index], bool)
                or not isinstance(rotation[index], (int, float))
                or not math.isfinite(rotation[index])
            ):
                return f"Facial target {target_id} has an invalid neutral transform."
            if not math.isclose(
                float(rotation[index]),
                declaration["neutralValue"],
                rel_tol=0.0,
                abs_tol=1e-9,
            ):
                return f"Facial control {semantic_id} neutral value is stale."
        if not set(profile["speechControlMask"]).issubset(raw_controls):
            return "speechControlMask references a missing rig control."
        return None

    @staticmethod
    def _failure(
        base: dict[str, Any], status: str, reason: str
    ) -> dict[str, Any]:
        return {
            **base,
            "status": status,
            "reason": reason,
            "structuralCompatibility": (
                "INCOMPATIBLE"
                if status.startswith("INCOMPATIBLE") or status == "INCOMPATIBLE_ADAPTER"
                else "NOT_CHECKED"
            ),
        }


def _easing(name: str, amount: float) -> float:
    if name not in _EASING_NAMES:
        raise RegistryError(f"Unsupported easing: {name}")
    if name == "linear":
        return amount
    if name == "smoothstep":
        return amount * amount * (3.0 - 2.0 * amount)
    if amount < 0.5:
        return 2.0 * amount * amount
    return 1.0 - ((-2.0 * amount + 2.0) ** 2) / 2.0


def _transition_amount(
    time_seconds: float, start_time: float, duration: float, easing: str
) -> float:
    start = _finite_number(start_time, "transition.startTime")
    span = _finite_number(duration, "transition.durationSeconds")
    if span <= 0:
        raise RegistryError("transition.durationSeconds must be positive")
    normalized = min(1.0, max(0.0, (time_seconds - start) / span))
    return _easing(easing, normalized)


def _expression_deltas(expression_id: str, profile: dict[str, Any]) -> dict[str, float]:
    if not isinstance(expression_id, str) or not expression_id:
        raise RegistryError("expression_id must be a non-empty string")
    if expression_id not in profile["expressionMappings"]:
        raise RegistryError(f"Unsupported expression for this profile: {expression_id}")
    mapping = profile["expressionMappings"][expression_id]
    if mapping["definitionHash"] != expression_definition_hash(expression_id):
        raise RegistryError(f"Expression mapping is stale: {expression_id}")
    return dict(
        mapping.get(
            "controlDeltas",
            dict(get_expression_definition(expression_id).control_deltas),
        )
    )


def _emotion_values(
    profile: dict[str, Any],
    expression_id: str,
    intensity: float,
    transition: dict[str, Any] | None,
    time_seconds: float,
) -> tuple[dict[str, float], float]:
    if profile["channelStatus"]["emotion"] != "SUPPORTED":
        raise RegistryError("Unsupported facial channel: emotion")
    intensity_value = _finite_number(intensity, "intensity")
    if not 0.0 <= intensity_value <= 1.0:
        raise RegistryError("intensity must be in [0, 1]")
    target = _expression_deltas(expression_id, profile)
    amount = 1.0
    if transition is not None:
        expected = {"fromExpressionId", "startTime", "durationSeconds", "easing"}
        if not isinstance(transition, dict) or set(transition) != expected:
            raise RegistryError("transition needs fromExpressionId, startTime, durationSeconds, and easing")
        source = _expression_deltas(transition["fromExpressionId"], profile)
        amount = _transition_amount(
            time_seconds,
            transition["startTime"],
            transition["durationSeconds"],
            transition["easing"],
        )
        target = {
            key: source.get(key, 0.0)
            + (target.get(key, 0.0) - source.get(key, 0.0)) * amount
            for key in EXPRESSION_CONTROL_IDS
        }
    return (
        {
            key: target.get(key, 0.0) * intensity_value
            for key in EXPRESSION_CONTROL_IDS
        },
        amount,
    )


def _blink_value(
    profile: dict[str, Any], request: dict[str, Any] | None, time_seconds: float
) -> float:
    if request is None:
        return 0.0
    if profile["channelStatus"]["blink"] != "SUPPORTED":
        raise RegistryError("Unsupported facial channel: blink")
    allowed = {"startTime", "durationSeconds", "intensity", "easing"}
    if not isinstance(request, dict) or set(request) - allowed or not {
        "startTime",
        "durationSeconds",
    }.issubset(request):
        raise RegistryError("blink needs startTime and durationSeconds")
    intensity = _finite_number(request.get("intensity", 1.0), "blink.intensity")
    if not 0.0 <= intensity <= 1.0:
        raise RegistryError("blink.intensity must be in [0, 1]")
    start = _finite_number(request["startTime"], "blink.startTime")
    duration = _finite_number(request["durationSeconds"], "blink.durationSeconds")
    if duration <= 0:
        raise RegistryError("blink.durationSeconds must be positive")
    easing = request.get("easing", "smoothstep")
    if easing not in _EASING_NAMES:
        raise RegistryError(f"Unsupported easing: {easing}")
    amount = (time_seconds - start) / duration
    if amount < 0.0 or amount > 1.0:
        return 0.0
    if amount <= 0.5:
        closure = _easing(easing, amount * 2.0)
    else:
        closure = 1.0 - _easing(easing, (amount - 0.5) * 2.0)
    return closure * intensity


def _gaze_values(
    profile: dict[str, Any], request: dict[str, Any] | None, time_seconds: float
) -> tuple[float, float]:
    if request is None:
        return 0.0, 0.0
    if profile["channelStatus"]["gaze"] != "SUPPORTED":
        raise RegistryError("Unsupported facial channel: gaze")
    required = {"x", "y"}
    optional = {
        "fromX",
        "fromY",
        "startTime",
        "durationSeconds",
        "intensity",
        "easing",
    }
    if (
        not isinstance(request, dict)
        or not required.issubset(request)
        or set(request) - (required | optional)
    ):
        raise RegistryError("gaze needs x and y and only declared transition fields")
    x = _finite_number(request["x"], "gaze.x")
    y = _finite_number(request["y"], "gaze.y")
    if not -1.0 <= x <= 1.0 or not -1.0 <= y <= 1.0:
        raise RegistryError("gaze x and y must be in [-1, 1]")
    intensity = _finite_number(request.get("intensity", 1.0), "gaze.intensity")
    if not 0.0 <= intensity <= 1.0:
        raise RegistryError("gaze.intensity must be in [0, 1]")
    transition_fields = {"fromX", "fromY", "startTime", "durationSeconds"}
    supplied_transition = transition_fields & set(request)
    if supplied_transition and supplied_transition != transition_fields:
        raise RegistryError("gaze transition needs fromX, fromY, startTime, and durationSeconds")
    if supplied_transition:
        from_x = _finite_number(request["fromX"], "gaze.fromX")
        from_y = _finite_number(request["fromY"], "gaze.fromY")
        if not -1.0 <= from_x <= 1.0 or not -1.0 <= from_y <= 1.0:
            raise RegistryError("gaze fromX and fromY must be in [-1, 1]")
        amount = _transition_amount(
            time_seconds,
            request["startTime"],
            request["durationSeconds"],
            request.get("easing", "smoothstep"),
        )
        x = from_x + (x - from_x) * amount
        y = from_y + (y - from_y) * amount
    elif "easing" in request:
        raise RegistryError("gaze.easing requires a gaze transition")
    return x * intensity, y * intensity


def _speech_values(
    profile: dict[str, Any],
    cues: list[dict[str, Any]] | None,
    time_seconds: float,
) -> dict[str, Any]:
    result = {
        "speechRequestPresent": cues is not None,
        "activeVisemeId": None,
        "speechWeight": 0.0,
        "controlValues": {},
        "requiredControls": [],
        "approximation": None,
    }
    if cues is None:
        return result
    if not isinstance(cues, list):
        raise RegistryError("speech_cues must be a list or None")
    if not cues:
        return result
    if profile["channelStatus"]["speech"] != "SUPPORTED":
        raise RegistryError("Unsupported facial channel: speech")
    if profile.get("recordSchemaVersion") != FACIAL_PROFILE_SCHEMA_VERSION:
        raise RegistryError("Legacy facial profile has no speech capability")

    expected = {"startTime", "endTime", "visemeId", "transition"}
    allowed = expected | {"intensity"}
    clean_cues: list[dict[str, Any]] = []
    for index, cue in enumerate(cues):
        if (
            not isinstance(cue, dict)
            or set(cue) - allowed
            or not expected.issubset(cue)
        ):
            raise RegistryError(
                f"speech_cues[{index}] needs startTime, endTime, visemeId, and transition"
            )
        start = _finite_number(cue["startTime"], f"speech_cues[{index}].startTime")
        end = _finite_number(cue["endTime"], f"speech_cues[{index}].endTime")
        if start >= end:
            raise RegistryError(f"speech_cues[{index}] must have startTime < endTime")
        viseme_id = cue["visemeId"]
        if not isinstance(viseme_id, str) or viseme_id not in VISEME_LIBRARY:
            raise RegistryError(f"Unknown viseme ID: {viseme_id!r}")
        if viseme_id not in profile["supportedVisemes"]:
            raise RegistryError(f"Unsupported viseme for this profile: {viseme_id}")
        mapping = profile["visemeMappings"][viseme_id]
        if mapping["definitionHash"] != viseme_definition_hash(viseme_id):
            raise RegistryError(f"Viseme mapping is stale: {viseme_id}")
        intensity = _finite_number(cue.get("intensity", 1.0), f"speech_cues[{index}].intensity")
        if not 0.0 <= intensity <= 1.0:
            raise RegistryError(f"speech_cues[{index}].intensity must be in [0, 1]")
        transition = cue["transition"]
        if not isinstance(transition, dict) or set(transition) != {
            "inSeconds",
            "outSeconds",
            "easing",
        }:
            raise RegistryError(
                f"speech_cues[{index}].transition needs inSeconds, outSeconds, and easing"
            )
        fade_in = _finite_number(
            transition["inSeconds"], f"speech_cues[{index}].transition.inSeconds"
        )
        fade_out = _finite_number(
            transition["outSeconds"], f"speech_cues[{index}].transition.outSeconds"
        )
        if fade_in < 0 or fade_out < 0 or fade_in + fade_out > end - start:
            raise RegistryError(
                f"speech_cues[{index}] transition durations exceed its cue interval"
            )
        easing = transition["easing"]
        if not isinstance(easing, str) or easing not in _EASING_NAMES:
            raise RegistryError(f"Unsupported speech transition easing: {easing}")
        clean_cues.append(
            {
                "startTime": start,
                "endTime": end,
                "visemeId": viseme_id,
                "intensity": intensity,
                "transition": {
                    "inSeconds": fade_in,
                    "outSeconds": fade_out,
                    "easing": easing,
                },
                "mapping": mapping,
            }
        )
    clean_cues.sort(key=lambda cue: (cue["startTime"], cue["endTime"]))
    for previous, following in zip(clean_cues, clean_cues[1:]):
        if previous["endTime"] > following["startTime"]:
            raise RegistryError("Overlapping speech cues are ambiguous")

    active = next(
        (
            cue
            for cue in clean_cues
            if cue["startTime"] <= time_seconds < cue["endTime"]
        ),
        None,
    )
    if active is None:
        return result
    transition = active["transition"]
    fade_in = transition["inSeconds"]
    fade_out = transition["outSeconds"]
    if fade_in:
        in_weight = _easing(
            transition["easing"],
            min(1.0, max(0.0, (time_seconds - active["startTime"]) / fade_in)),
        )
    else:
        in_weight = 1.0
    if fade_out:
        out_weight = _easing(
            transition["easing"],
            min(1.0, max(0.0, (active["endTime"] - time_seconds) / fade_out)),
        )
    else:
        out_weight = 1.0
    weight = active["intensity"] * min(in_weight, out_weight)
    mapping = active["mapping"]
    return {
        **result,
        "activeVisemeId": active["visemeId"],
        "speechWeight": weight,
        "controlValues": dict(mapping["controlValues"]),
        "requiredControls": list(mapping["requiredControls"]),
        "approximation": mapping["approximation"],
    }


def _compose_facial_pose(
    base_rig: dict[str, Any],
    current_rig: dict[str, Any],
    profile: dict[str, Any],
    time_seconds: float,
    *,
    expression_id: str = NEUTRAL_EXPRESSION_ID,
    intensity: float = 1.0,
    transition: dict[str, Any] | None = None,
    blink: dict[str, Any] | None = None,
    gaze: dict[str, Any] | None = None,
    speech_cues: list[dict[str, Any]] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compose facial local controls onto the current body pose from immutable baseline data."""
    time_value = _finite_number(time_seconds, "time_seconds")
    emotion, transition_amount = _emotion_values(
        profile, expression_id, intensity, transition, time_value
    )
    blink_value = _blink_value(profile, blink, time_value)
    gaze_x, gaze_y = _gaze_values(profile, gaze, time_value)
    speech = _speech_values(profile, speech_cues, time_value)
    for semantic_id in speech["requiredControls"]:
        emotion_value = emotion.get(semantic_id, 0.0)
        viseme_value = speech["controlValues"][semantic_id]
        weight = speech["speechWeight"]
        emotion[semantic_id] = emotion_value + (viseme_value - emotion_value) * weight
    channel_values = {
        **emotion,
        "blink_close": blink_value,
        "gaze_x": gaze_x,
        "gaze_y": gaze_y,
    }
    pose = copy.deepcopy(current_rig)
    local_controls: dict[str, float] = {}
    for semantic_id, declaration in profile["controls"].items():
        target_id = declaration["rigControlId"]
        rig_control = pose["controls"][target_id]
        base_node_path = base_rig["controls"][target_id]["nodePath"]
        channel = rig_control["channel"]
        if base_node_path != rig_control["nodePath"] or channel not in _TRANSFORM_CHANNELS:
            raise RegistryError(f"Facial control binding changed: {semantic_id}")
        node_path = rig_control["nodePath"]
        index = _TRANSFORM_CHANNELS[channel]
        neutral_value = base_rig["nodes"][node_path]["localTransform"]["rotation"][index]
        if not math.isclose(
            float(neutral_value),
            declaration["neutralValue"],
            rel_tol=0.0,
            abs_tol=1e-9,
        ):
            raise RegistryError(f"Facial neutral baseline changed: {semantic_id}")
        semantic_value = channel_values.get(semantic_id, 0.0)
        local_value = declaration["neutralValue"] + semantic_value * declaration["scale"]
        if (
            local_value < declaration["minValue"] - 1e-9
            or local_value > declaration["maxValue"] + 1e-9
        ):
            raise RegistryError(f"Facial value exceeds range: {semantic_id}")
        pose["nodes"][node_path]["localTransform"]["rotation"][index] = local_value
        local_controls[semantic_id] = local_value
    return pose, {
        "expressionId": expression_id,
        "intensity": float(intensity),
        "transitionWeight": transition_amount,
        "blinkClosure": blink_value,
        "gaze": {"x": gaze_x, "y": gaze_y},
        "speechRequestPresent": speech["speechRequestPresent"],
        "activeVisemeId": speech["activeVisemeId"],
        "speechWeight": speech["speechWeight"],
        "speechApproximation": speech["approximation"],
        "localControls": local_controls,
        "timeSeconds": time_value,
    }
