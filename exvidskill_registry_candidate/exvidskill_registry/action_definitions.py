"""Small versioned action definitions persisted beside the character registry."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from .profiles import (
    ROOT_MOTION_POLICIES,
    RigCapabilityStore,
    _canonical_bytes,
    _record_hash,
    _validate_action_id,
)
from .registry import RegistryError, _nonempty

ACTION_DEFINITION_SCHEMA_VERSION = 1
_ACTION_DEFINITION_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "actionId",
    "actionVersion",
    "semantic",
    "evaluatorId",
    "durationSeconds",
    "loop",
    "requiredRigControls",
    "parameters",
    "rootMotionPolicy",
    "compatibleAdapters",
    "contentHash",
}


def create_walk_action_definition(
    *,
    adapter_id: str = "exvid.headless.reference",
    adapter_version: str = "1.0.0",
    action_version: str = "1.0.0",
    root_motion_policy: str = "IN_PLACE",
) -> dict[str, Any]:
    """Create the bounded cyclic walk definition used by the reference adapter."""
    record = {
        "recordType": "EXVID_ACTION_DEFINITION",
        "recordSchemaVersion": ACTION_DEFINITION_SCHEMA_VERSION,
        "actionId": "walk",
        "actionVersion": _nonempty(action_version, "actionVersion"),
        "semantic": "cyclic body-plan-specific propulsion",
        "evaluatorId": "cyclic_propulsion_v1",
        "durationSeconds": 1.0,
        "loop": True,
        "requiredRigControls": ["propulsion_left", "propulsion_right"],
        "parameters": {
            "rate": {"min": 0.25, "max": 2.0, "default": 1.0},
            "amplitude": {"min": 0.0, "max": 0.6, "default": 0.35},
        },
        "rootMotionPolicy": root_motion_policy,
        "compatibleAdapters": [
            {
                "adapterId": _nonempty(adapter_id, "adapterId"),
                "versions": [_nonempty(adapter_version, "adapterVersion")],
            }
        ],
        "contentHash": "",
    }
    _validate_action_definition(record, check_hash=False)
    record["contentHash"] = _record_hash(record, {"contentHash"})
    return record


def _validate_action_definition(
    record: Any, *, check_hash: bool
) -> dict[str, Any]:
    if not isinstance(record, dict) or set(record) != _ACTION_DEFINITION_KEYS:
        raise RegistryError("Invalid action definition fields")
    if record["recordType"] != "EXVID_ACTION_DEFINITION":
        raise RegistryError("Invalid action definition recordType")
    if (
        isinstance(record["recordSchemaVersion"], bool)
        or not isinstance(record["recordSchemaVersion"], int)
        or record["recordSchemaVersion"] != ACTION_DEFINITION_SCHEMA_VERSION
    ):
        raise RegistryError("Unsupported action definition schema version")
    _validate_action_id(record["actionId"])
    _nonempty(record["actionVersion"], "actionVersion")
    _nonempty(record["semantic"], "semantic")
    if record["evaluatorId"] != "cyclic_propulsion_v1" or record["actionId"] != "walk":
        raise RegistryError("This reference implementation only evaluates walk/cyclic_propulsion_v1")
    duration = record["durationSeconds"]
    if (
        isinstance(duration, bool)
        or not isinstance(duration, (int, float))
        or not math.isfinite(duration)
        or duration <= 0
    ):
        raise RegistryError("durationSeconds must be a positive finite number")
    if record["loop"] is not True:
        raise RegistryError("cyclic_propulsion_v1 requires loop=true")
    controls = record["requiredRigControls"]
    if not isinstance(controls, list) or not controls:
        raise RegistryError("requiredRigControls must be a non-empty list")
    clean_controls = [_nonempty(control, "requiredRigControl") for control in controls]
    if len(set(clean_controls)) != len(clean_controls):
        raise RegistryError("Duplicate required rig control")
    parameters = record["parameters"]
    if not isinstance(parameters, dict) or not parameters:
        raise RegistryError("parameters must be a non-empty object")
    for name, bounds in parameters.items():
        _nonempty(name, "parameter name")
        if not isinstance(bounds, dict) or set(bounds) != {"min", "max", "default"}:
            raise RegistryError(f"Invalid action parameter definition: {name}")
        minimum, maximum, default = bounds["min"], bounds["max"], bounds["default"]
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in (minimum, maximum, default)
        ) or minimum > default or default > maximum:
            raise RegistryError(f"Invalid action parameter bounds: {name}")
    if not isinstance(record["rootMotionPolicy"], str) or (
        record["rootMotionPolicy"] not in ROOT_MOTION_POLICIES
    ):
        raise RegistryError("Invalid canonical rootMotionPolicy")
    adapters = record["compatibleAdapters"]
    if not isinstance(adapters, list) or not adapters:
        raise RegistryError("compatibleAdapters must be a non-empty list")
    adapter_ids = set()
    for adapter in adapters:
        if not isinstance(adapter, dict) or set(adapter) != {"adapterId", "versions"}:
            raise RegistryError("Invalid compatible adapter requirement")
        adapter_id = _nonempty(adapter["adapterId"], "adapterId")
        if adapter_id in adapter_ids:
            raise RegistryError(f"Duplicate compatible adapter: {adapter_id}")
        adapter_ids.add(adapter_id)
        versions = adapter["versions"]
        if not isinstance(versions, list) or not versions:
            raise RegistryError("Compatible adapter versions must be a non-empty list")
        clean_versions = [_nonempty(version, "adapter version") for version in versions]
        if len(set(clean_versions)) != len(clean_versions):
            raise RegistryError(f"Duplicate adapter version for {adapter_id}")
    _canonical_bytes(record)
    if check_hash and record["contentHash"] != _record_hash(record, {"contentHash"}):
        raise RegistryError("Action definition contentHash mismatch")
    return record


def validate_action_definition(record: Any) -> dict[str, Any]:
    return _validate_action_definition(record, check_hash=True)


class ActionDefinitionStore:
    """Store immutable action definitions in the existing project namespace."""

    def __init__(self, project_root: str | Path):
        self.records = RigCapabilityStore(project_root)

    def write(self, record: dict[str, Any]) -> str:
        validate_action_definition(record)
        return self.records._write_hashed_record(
            "action-definitions", record["contentHash"], record
        )

    def read(self, reference: str) -> dict[str, Any]:
        return validate_action_definition(self.records.read_record(reference))
