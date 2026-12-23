"""Immutable, project-local rig, capability, and validation-evidence records."""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
from typing import Any

from .registry import (
    RegistryError,
    _nonempty,
    _unique_object,
    _validate_id,
    _validate_portable_ref,
)

PROFILE_SCHEMA_VERSION = 1
EVIDENCE_SCHEMA_VERSION = 1
RIG_MODES = {"PROCEDURAL_RIG", "SKELETAL_RIG", "HYBRID_RIG"}
ROOT_MOTION_POLICIES = {"IN_PLACE", "ROOT_MOTION_INCLUDED", "ROOT_MOTION_SEPARATED"}
CANONICAL_ACTION_IDS = {
    "idle",
    "walk",
    "run",
    "sprint",
    "jump",
    "fall",
    "land",
    "dodge_left",
    "dodge_right",
    "turn",
    "hit_react",
    "recover",
}
_HASH_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_RIG_PROFILE_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "profileVersion",
    "characterId",
    "assetRevision",
    "assetSourceSha256",
    "bodyPlan",
    "rigMode",
    "controlMap",
    "axes",
    "units",
    "origin",
    "contactProfile",
    "rigSourceRef",
    "rigSourceSha256",
    "contentHash",
}
_LEGACY_RIG_PROFILE_KEYS = _RIG_PROFILE_KEYS - {
    "rigSourceRef",
    "rigSourceSha256",
}
_CAPABILITY_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "capabilityVersion",
    "characterId",
    "assetRevision",
    "assetSourceSha256",
    "bodyPlan",
    "rigProfileHash",
    "adapterCompatibility",
    "actions",
    "capabilityDefinitionHash",
    "contentHash",
}
_CAPABILITY_OPTIONAL_KEYS = {"facialProfileRef"}
_EVIDENCE_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "characterId",
    "assetRevision",
    "assetSourceSha256",
    "rigProfileHash",
    "capabilityDefinitionHash",
    "actionId",
    "adapterId",
    "adapterVersion",
    "result",
    "verifier",
    "runtimeVersion",
    "verifiedAt",
    "artifactRef",
    "artifactSha256",
    "recordHash",
}
_RUNTIME_ARTIFACT_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "characterId",
    "assetRevision",
    "assetSourceSha256",
    "rigProfileHash",
    "capabilityDefinitionHash",
    "actionId",
    "adapterId",
    "adapterVersion",
    "result",
    "verifier",
    "runtimeVersion",
    "verifiedAt",
}


def _positive_version(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise RegistryError(f"{label} must be a positive integer")
    return value


def _valid_hash(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _HASH_PATTERN.fullmatch(value):
        raise RegistryError(f"{label} must be a lowercase SHA-256 digest")
    return value


def _canonical_bytes(record: dict[str, Any]) -> bytes:
    try:
        return json.dumps(
            record,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise RegistryError(f"Record is not valid JSON data: {exc}") from exc


def _record_hash(record: dict[str, Any], excluded: set[str]) -> str:
    payload = {key: value for key, value in record.items() if key not in excluded}
    return hashlib.sha256(_canonical_bytes(payload)).hexdigest()


def create_rig_profile(
    *,
    character_id: str,
    asset_revision: str,
    asset_source_sha256: str,
    body_plan: str,
    rig_mode: str,
    control_map: dict[str, str],
    axes: dict[str, str],
    units: str,
    origin: str,
    profile_version: int = 1,
    contact_profile: dict[str, Any] | None = None,
    rig_source_ref: str | None = None,
    rig_source_sha256: str | None = None,
) -> dict[str, Any]:
    """Create a versioned declarative rig profile; it does not inspect a rig."""
    record = {
        "recordType": "EXVID_RIG_PROFILE",
        "recordSchemaVersion": PROFILE_SCHEMA_VERSION,
        "profileVersion": _positive_version(profile_version, "profileVersion"),
        "characterId": _validate_id(character_id),
        "assetRevision": _nonempty(asset_revision, "assetRevision"),
        "assetSourceSha256": _valid_hash(asset_source_sha256, "assetSourceSha256"),
        "bodyPlan": _nonempty(body_plan, "bodyPlan"),
        "rigMode": rig_mode,
        "controlMap": dict(control_map) if isinstance(control_map, dict) else control_map,
        "axes": dict(axes) if isinstance(axes, dict) else axes,
        "units": _nonempty(units, "units"),
        "origin": _nonempty(origin, "origin"),
        "contactProfile": contact_profile,
        "rigSourceRef": (
            _validate_portable_ref(rig_source_ref, "rigSourceRef")
            if rig_source_ref is not None
            else None
        ),
        "rigSourceSha256": (
            _valid_hash(rig_source_sha256, "rigSourceSha256")
            if rig_source_sha256 is not None
            else None
        ),
        "contentHash": "",
    }
    _validate_rig_profile_fields(record, check_hash=False)
    record["contentHash"] = _record_hash(record, {"contentHash"})
    return record


def create_capability_record(
    *,
    character_id: str,
    asset_revision: str,
    asset_source_sha256: str,
    body_plan: str,
    rig_profile_hash: str,
    adapter_compatibility: list[dict[str, Any]],
    actions: list[dict[str, Any]],
    capability_version: int = 1,
    facial_profile_ref: str | None = None,
) -> dict[str, Any]:
    """Create a versioned action declaration tied to one rig-profile hash."""
    record = {
        "recordType": "EXVID_CAPABILITY_RECORD",
        "recordSchemaVersion": PROFILE_SCHEMA_VERSION,
        "capabilityVersion": _positive_version(capability_version, "capabilityVersion"),
        "characterId": _validate_id(character_id),
        "assetRevision": _nonempty(asset_revision, "assetRevision"),
        "assetSourceSha256": _valid_hash(asset_source_sha256, "assetSourceSha256"),
        "bodyPlan": _nonempty(body_plan, "bodyPlan"),
        "rigProfileHash": _valid_hash(rig_profile_hash, "rigProfileHash"),
        "adapterCompatibility": adapter_compatibility,
        "actions": actions,
        "capabilityDefinitionHash": "",
        "contentHash": "",
    }
    if facial_profile_ref is not None:
        record["facialProfileRef"] = _validate_portable_ref(
            facial_profile_ref, "facialProfileRef"
        )
    _validate_capability_fields(record, check_hash=False)
    record["capabilityDefinitionHash"] = capability_definition_hash(record)
    record["contentHash"] = _record_hash(record, {"contentHash"})
    return record


def capability_definition_hash(record: dict[str, Any]) -> str:
    """Hash action semantics without optional evidence pointers (avoids cycles)."""
    payload = {
        key: value
        for key, value in record.items()
        if key
        not in {
            "contentHash",
            "capabilityDefinitionHash",
            "facialProfileRef",
        }
    }
    payload["actions"] = [
        {key: value for key, value in action.items() if key != "validationEvidence"}
        for action in payload["actions"]
    ]
    return hashlib.sha256(_canonical_bytes(payload)).hexdigest()


def create_validation_evidence(
    project_root: str | Path,
    *,
    character_id: str,
    asset_revision: str,
    asset_source_sha256: str,
    rig_profile_hash: str,
    capability_definition_hash_value: str,
    action_id: str,
    adapter_id: str,
    adapter_version: str,
    result: str,
    verifier: str,
    runtime_version: str,
    verified_at: str,
    artifact_ref: str,
) -> dict[str, Any]:
    """Create a bound evidence record and hash its referenced artifact bytes."""
    store = RigCapabilityStore(project_root)
    clean_artifact_ref, artifact_path = store.resolve_file(artifact_ref)
    artifact, _ = _read_runtime_artifact(store, clean_artifact_ref)
    record = {
        "recordType": "EXVID_RUNTIME_EVIDENCE",
        "recordSchemaVersion": EVIDENCE_SCHEMA_VERSION,
        "characterId": _validate_id(character_id),
        "assetRevision": _nonempty(asset_revision, "assetRevision"),
        "assetSourceSha256": _valid_hash(asset_source_sha256, "assetSourceSha256"),
        "rigProfileHash": _valid_hash(rig_profile_hash, "rigProfileHash"),
        "capabilityDefinitionHash": _valid_hash(
            capability_definition_hash_value, "capabilityDefinitionHash"
        ),
        "actionId": _validate_action_id(action_id),
        "adapterId": _nonempty(adapter_id, "adapterId"),
        "adapterVersion": _nonempty(adapter_version, "adapterVersion"),
        "result": result,
        "verifier": _nonempty(verifier, "verifier"),
        "runtimeVersion": _nonempty(runtime_version, "runtimeVersion"),
        "verifiedAt": _nonempty(verified_at, "verifiedAt"),
        "artifactRef": clean_artifact_ref,
        "artifactSha256": _hash_file(artifact_path),
        "recordHash": "",
    }
    _validate_evidence_fields(record, check_hash=False)
    if any(
        artifact[key] != record[key]
        for key in (
            "characterId",
            "assetRevision",
            "assetSourceSha256",
            "rigProfileHash",
            "capabilityDefinitionHash",
            "actionId",
            "adapterId",
            "adapterVersion",
            "result",
            "verifier",
            "runtimeVersion",
            "verifiedAt",
        )
    ):
        raise RegistryError("Runtime artifact does not match the requested evidence binding")
    record["recordHash"] = _record_hash(record, {"recordHash"})
    return record


def _validate_action_id(value: Any) -> str:
    action_id = _nonempty(value, "actionId")
    if action_id not in CANONICAL_ACTION_IDS:
        raise RegistryError(f"Unknown canonical actionId: {action_id}")
    return action_id


def _validate_rig_profile_fields(record: Any, *, check_hash: bool) -> dict[str, Any]:
    if not isinstance(record, dict) or frozenset(record) not in {
        frozenset(_RIG_PROFILE_KEYS),
        frozenset(_LEGACY_RIG_PROFILE_KEYS),
    }:
        raise RegistryError("Invalid rig profile fields")
    if record["recordType"] != "EXVID_RIG_PROFILE":
        raise RegistryError("Invalid rig profile recordType")
    if (
        isinstance(record["recordSchemaVersion"], bool)
        or not isinstance(record["recordSchemaVersion"], int)
        or record["recordSchemaVersion"] != PROFILE_SCHEMA_VERSION
    ):
        raise RegistryError("Unsupported rig profile schema version")
    _positive_version(record["profileVersion"], "profileVersion")
    _validate_id(record["characterId"])
    _nonempty(record["assetRevision"], "assetRevision")
    _valid_hash(record["assetSourceSha256"], "assetSourceSha256")
    _nonempty(record["bodyPlan"], "bodyPlan")
    if not isinstance(record["rigMode"], str) or record["rigMode"] not in RIG_MODES:
        raise RegistryError("rigMode must be PROCEDURAL_RIG, SKELETAL_RIG, or HYBRID_RIG")
    control_map = record["controlMap"]
    if not isinstance(control_map, dict):
        raise RegistryError("controlMap must be an object")
    for key, value in control_map.items():
        _nonempty(key, "controlMap key")
        _nonempty(value, f"controlMap.{key}")
    axes = record["axes"]
    if not isinstance(axes, dict) or set(axes) != {"forward", "up"}:
        raise RegistryError("axes must declare forward and up")
    _nonempty(axes["forward"], "axes.forward")
    _nonempty(axes["up"], "axes.up")
    _nonempty(record["units"], "units")
    _nonempty(record["origin"], "origin")
    contact_profile = record["contactProfile"]
    if contact_profile is not None and not isinstance(contact_profile, dict):
        raise RegistryError("contactProfile must be an object or null")
    if "rigSourceRef" in record:
        rig_ref, rig_hash = record["rigSourceRef"], record["rigSourceSha256"]
        if (rig_ref is None) != (rig_hash is None):
            raise RegistryError("rigSourceRef and rigSourceSha256 must be set together")
        if rig_ref is not None:
            _validate_portable_ref(rig_ref, "rigSourceRef")
            _valid_hash(rig_hash, "rigSourceSha256")
    _canonical_bytes(record)
    if check_hash and _valid_hash(record["contentHash"], "contentHash") != _record_hash(
        record, {"contentHash"}
    ):
        raise RegistryError("Rig profile contentHash mismatch")
    return record


def _validate_capability_fields(record: Any, *, check_hash: bool) -> dict[str, Any]:
    if not isinstance(record, dict) or frozenset(record) not in {
        frozenset(_CAPABILITY_KEYS),
        frozenset(_CAPABILITY_KEYS | _CAPABILITY_OPTIONAL_KEYS),
    }:
        raise RegistryError("Invalid capability record fields")
    if record["recordType"] != "EXVID_CAPABILITY_RECORD":
        raise RegistryError("Invalid capability recordType")
    if (
        isinstance(record["recordSchemaVersion"], bool)
        or not isinstance(record["recordSchemaVersion"], int)
        or record["recordSchemaVersion"] != PROFILE_SCHEMA_VERSION
    ):
        raise RegistryError("Unsupported capability record schema version")
    _positive_version(record["capabilityVersion"], "capabilityVersion")
    _validate_id(record["characterId"])
    _nonempty(record["assetRevision"], "assetRevision")
    _valid_hash(record["assetSourceSha256"], "assetSourceSha256")
    _nonempty(record["bodyPlan"], "bodyPlan")
    _valid_hash(record["rigProfileHash"], "rigProfileHash")
    if "facialProfileRef" in record:
        _validate_portable_ref(record["facialProfileRef"], "facialProfileRef")
    adapters = record["adapterCompatibility"]
    if not isinstance(adapters, list):
        raise RegistryError("adapterCompatibility must be a list")
    seen_adapters = set()
    for adapter in adapters:
        if not isinstance(adapter, dict) or set(adapter) != {"adapterId", "versions"}:
            raise RegistryError("Each adapter compatibility entry needs adapterId and versions")
        adapter_id = _nonempty(adapter["adapterId"], "adapterId")
        versions = adapter["versions"]
        if not isinstance(versions, list) or not versions:
            raise RegistryError("Adapter versions must be a non-empty list")
        clean_versions = [_nonempty(version, "adapter version") for version in versions]
        if len(set(clean_versions)) != len(clean_versions):
            raise RegistryError("Duplicate compatible adapter version")
        if adapter_id in seen_adapters:
            raise RegistryError(f"Duplicate adapterId: {adapter_id}")
        seen_adapters.add(adapter_id)
    actions = record["actions"]
    if not isinstance(actions, list) or not actions:
        raise RegistryError("actions must be a non-empty list")
    seen_actions = set()
    for action in actions:
        _validate_action(action)
        if action["actionId"] in seen_actions:
            raise RegistryError(f"Duplicate actionId: {action['actionId']}")
        seen_actions.add(action["actionId"])
    _canonical_bytes(record)
    if check_hash:
        if _valid_hash(
            record["capabilityDefinitionHash"], "capabilityDefinitionHash"
        ) != capability_definition_hash(record):
            raise RegistryError("Capability definition hash mismatch")
        if _valid_hash(record["contentHash"], "contentHash") != _record_hash(
            record, {"contentHash"}
        ):
            raise RegistryError("Capability contentHash mismatch")
    return record


def _validate_action(action: Any) -> dict[str, Any]:
    required_keys = {
        "actionId",
        "status",
        "requiredRigControls",
        "parameters",
        "rootMotionPolicy",
    }
    if not isinstance(action, dict) or not required_keys.issubset(action):
        raise RegistryError("Invalid action capability fields")
    if set(action) - (required_keys | {"reason", "validationEvidence"}):
        raise RegistryError("Unsupported action capability fields")
    _validate_action_id(action["actionId"])
    status = action["status"]
    if not isinstance(status, str) or status not in {
        "SUPPORTED", "UNSUPPORTED", "NOT_APPLICABLE"
    }:
        raise RegistryError(f"Invalid action status: {status}")
    controls = action["requiredRigControls"]
    if not isinstance(controls, list):
        raise RegistryError("requiredRigControls must be a list")
    clean_controls = [_nonempty(control, "required rig control") for control in controls]
    if len(set(clean_controls)) != len(clean_controls):
        raise RegistryError("Duplicate required rig control")
    parameters = action["parameters"]
    if not isinstance(parameters, dict):
        raise RegistryError("parameters must be an object")
    for name, bounds in parameters.items():
        _nonempty(name, "parameter name")
        if not isinstance(bounds, dict) or set(bounds) != {
            "type", "min", "max", "required"
        }:
            raise RegistryError(f"Invalid parameter declaration: {name}")
        if bounds["type"] != "number":
            raise RegistryError(f"Unsupported parameter type: {name}")
        minimum, maximum = bounds["min"], bounds["max"]
        if (
            isinstance(minimum, bool)
            or isinstance(maximum, bool)
            or not isinstance(minimum, (int, float))
            or not isinstance(maximum, (int, float))
            or not math.isfinite(minimum)
            or not math.isfinite(maximum)
            or minimum > maximum
        ):
            raise RegistryError(f"Invalid numeric bounds: {name}")
        if not isinstance(bounds["required"], bool):
            raise RegistryError(f"Parameter required flag must be boolean: {name}")
    policy = action["rootMotionPolicy"]
    if status == "SUPPORTED":
        if not isinstance(policy, str) or policy not in ROOT_MOTION_POLICIES:
            raise RegistryError("Supported actions require a canonical root-motion policy")
    elif policy is not None and (
        not isinstance(policy, str) or policy not in ROOT_MOTION_POLICIES
    ):
        raise RegistryError("Invalid root-motion policy")
    if status != "SUPPORTED":
        _nonempty(action.get("reason"), "reason")
    evidence = action.get("validationEvidence")
    if evidence is not None:
        if not isinstance(evidence, dict) or set(evidence) != {"recordRef", "recordHash"}:
            raise RegistryError("validationEvidence needs recordRef and recordHash")
        _validate_portable_ref(evidence["recordRef"], "validationEvidence.recordRef")
        _valid_hash(evidence["recordHash"], "validationEvidence.recordHash")
    return action


def _validate_evidence_fields(record: Any, *, check_hash: bool) -> dict[str, Any]:
    if not isinstance(record, dict) or set(record) != _EVIDENCE_KEYS:
        raise RegistryError("Invalid runtime evidence fields")
    if record["recordType"] != "EXVID_RUNTIME_EVIDENCE":
        raise RegistryError("Invalid runtime evidence recordType")
    if (
        isinstance(record["recordSchemaVersion"], bool)
        or not isinstance(record["recordSchemaVersion"], int)
        or record["recordSchemaVersion"] != EVIDENCE_SCHEMA_VERSION
    ):
        raise RegistryError("Unsupported runtime evidence schema version")
    _validate_id(record["characterId"])
    _nonempty(record["assetRevision"], "assetRevision")
    for key in (
        "assetSourceSha256",
        "rigProfileHash",
        "capabilityDefinitionHash",
        "artifactSha256",
    ):
        _valid_hash(record[key], key)
    _validate_action_id(record["actionId"])
    for key in ("adapterId", "adapterVersion", "verifier", "runtimeVersion", "verifiedAt"):
        _nonempty(record[key], key)
    if not isinstance(record["result"], str) or record["result"] not in {"PASS", "FAIL"}:
        raise RegistryError("Evidence result must be PASS or FAIL")
    _validate_portable_ref(record["artifactRef"], "artifactRef")
    _canonical_bytes(record)
    if check_hash and _valid_hash(record["recordHash"], "recordHash") != _record_hash(
        record, {"recordHash"}
    ):
        raise RegistryError("Runtime evidence recordHash mismatch")
    return record


def _read_runtime_artifact(
    store: "RigCapabilityStore", ref: str
) -> tuple[dict[str, Any], Path]:
    clean_ref, path = store.resolve_file(ref)
    try:
        with path.open("r", encoding="utf-8") as stream:
            artifact = json.load(stream, object_pairs_hook=_unique_object)
    except (OSError, UnicodeError, json.JSONDecodeError, RegistryError) as exc:
        raise RegistryError(f"Cannot read runtime evidence artifact: {clean_ref}: {exc}") from exc
    if not isinstance(artifact, dict) or set(artifact) != _RUNTIME_ARTIFACT_KEYS:
        raise RegistryError("Runtime evidence artifact has invalid fields")
    if artifact["recordType"] != "EXVID_RUNTIME_VALIDATION_RESULT":
        raise RegistryError("Invalid runtime evidence artifact recordType")
    if (
        isinstance(artifact["recordSchemaVersion"], bool)
        or not isinstance(artifact["recordSchemaVersion"], int)
        or artifact["recordSchemaVersion"] != EVIDENCE_SCHEMA_VERSION
    ):
        raise RegistryError("Unsupported runtime evidence artifact schema version")
    _validate_id(artifact["characterId"])
    _nonempty(artifact["assetRevision"], "assetRevision")
    for key in ("assetSourceSha256", "rigProfileHash", "capabilityDefinitionHash"):
        _valid_hash(artifact[key], key)
    _validate_action_id(artifact["actionId"])
    for key in ("adapterId", "adapterVersion", "verifier", "runtimeVersion", "verifiedAt"):
        _nonempty(artifact[key], key)
    if not isinstance(artifact["result"], str) or artifact["result"] not in {"PASS", "FAIL"}:
        raise RegistryError("Runtime artifact result must be PASS or FAIL")
    _canonical_bytes(artifact)
    return artifact, path


def validate_rig_profile(record: Any) -> dict[str, Any]:
    return _validate_rig_profile_fields(record, check_hash=True)


def validate_capability_record(record: Any) -> dict[str, Any]:
    return _validate_capability_fields(record, check_hash=True)


def validate_evidence_record(record: Any) -> dict[str, Any]:
    return _validate_evidence_fields(record, check_hash=True)


class RigCapabilityStore:
    """Immutable JSON sidecars stored inside the existing EXVIDSkill namespace."""

    def __init__(self, project_root: str | Path):
        self.project_root = Path(project_root).expanduser().resolve()
        if not self.project_root.is_dir():
            raise RegistryError(f"Project root does not exist: {self.project_root}")

    def write_rig_profile(self, record: dict[str, Any]) -> str:
        validate_rig_profile(record)
        if record.get("rigSourceRef") is not None:
            _, source_path = self.resolve_file(record["rigSourceRef"])
            if _hash_file(source_path) != record["rigSourceSha256"]:
                raise RegistryError("rigSourceSha256 does not match the referenced rig source")
        return self._write_hashed_record("rig-profiles", record["contentHash"], record)

    def write_capability_record(self, record: dict[str, Any]) -> str:
        validate_capability_record(record)
        return self._write_hashed_record("capabilities", record["contentHash"], record)

    def write_evidence_record(self, record: dict[str, Any]) -> str:
        validate_evidence_record(record)
        return self._write_hashed_record("evidence", record["recordHash"], record)

    def read_record(self, ref: str) -> dict[str, Any]:
        clean_ref, path = self.resolve_file(ref)
        del clean_ref
        try:
            with path.open("r", encoding="utf-8") as stream:
                record = json.load(stream, object_pairs_hook=_unique_object)
        except FileNotFoundError:
            raise
        except (OSError, UnicodeError, json.JSONDecodeError, RegistryError) as exc:
            raise RegistryError(f"Cannot read project record: {ref}: {exc}") from exc
        if not isinstance(record, dict):
            raise RegistryError(f"Project record must be a JSON object: {ref}")
        return record

    def resolve_file(self, ref: str) -> tuple[str, Path]:
        clean_ref = _validate_portable_ref(ref, "record reference")
        candidate = self.project_root.joinpath(*PurePosixPath(clean_ref).parts)
        if any(part.is_symlink() for part in (candidate, *candidate.parents) if part != self.project_root.parent):
            raise RegistryError(f"Project record path cannot use symbolic links: {ref}")
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(self.project_root)
        except FileNotFoundError:
            raise
        except (OSError, ValueError) as exc:
            raise RegistryError(f"Record must resolve inside the project: {ref}") from exc
        if not resolved.is_file():
            raise RegistryError(f"Record reference is not a file: {ref}")
        return resolved.relative_to(self.project_root).as_posix(), resolved

    def _write_hashed_record(self, category: str, digest: str, record: dict[str, Any]) -> str:
        relative = PurePosixPath(".exvidskill") / category / f"{digest}.json"
        ref = relative.as_posix()
        target = self.project_root.joinpath(*relative.parts)
        if any(part.is_symlink() for part in (target, *target.parents) if part != self.project_root.parent):
            raise RegistryError(f"Project record path cannot use symbolic links: {ref}")
        target.parent.mkdir(parents=True, exist_ok=True)
        data = json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        try:
            with target.open("xb") as stream:
                stream.write(data.encode("utf-8"))
                stream.flush()
                os.fsync(stream.fileno())
        except FileExistsError:
            try:
                if target.read_text(encoding="utf-8") == data:
                    return ref
            except OSError as exc:
                raise RegistryError(f"Cannot inspect existing record: {ref}") from exc
            raise RegistryError(f"Refusing to overwrite immutable record: {ref}")
        except OSError as exc:
            raise RegistryError(f"Cannot persist project record: {ref}: {exc}") from exc
        return ref


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise RegistryError(f"Cannot hash project file: {path}") from exc
    return digest.hexdigest()
