"""Versioned action sequences and context-local execution state."""
from __future__ import annotations

import copy
import math
from pathlib import Path
from typing import Any
from uuid import uuid4

from .action_definitions import ActionDefinitionStore
from .adapter import AdapterBindingError, CharacterAdapterInterface, AdapterContext
from .profiles import (
    RigCapabilityStore,
    _canonical_bytes,
    _record_hash,
    _valid_hash,
)
from .registry import RegistryError, _nonempty, _validate_id

ACTION_SEQUENCE_SCHEMA_VERSION = 1
_SEQUENCE_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "sequenceId",
    "sequenceRevision",
    "characterInstanceId",
    "characterId",
    "assetRevision",
    "assetSourceSha256",
    "startTimeSeconds",
    "endTimeSeconds",
    "bodyCues",
    "facialCues",
    "gapBehavior",
    "facialTemplateRef",
    "contentHash",
}
_FACIAL_EXPRESSION_IDS = {
    "neutral",
    "cool_smile",
    "happy",
    "focused",
    "surprised",
    "panicked",
    "adventurous",
}
_FACIAL_VOWEL_IDS = {"REST", "A", "I", "U", "E", "E_PEPET", "O"}


def _finite_number(value: Any, label: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        raise RegistryError(f"{label} must be a finite number")
    return float(value)


def _validate_action_parameters(
    parameters: Any, definition: dict[str, Any]
) -> dict[str, float]:
    if not isinstance(parameters, dict):
        raise RegistryError("Action cue parameters must be an object")
    resolved = {
        name: float(bounds["default"])
        for name, bounds in definition["parameters"].items()
    }
    for name, value in parameters.items():
        bounds = definition["parameters"].get(name)
        if bounds is None:
            raise RegistryError(f"Unknown action parameter: {name}")
        number = _finite_number(value, f"Action parameter {name}")
        if number < bounds["min"] or number > bounds["max"]:
            raise RegistryError(f"Action parameter {name} is outside its supported range")
        resolved[name] = number
    return resolved


def _validate_sequence_record(
    record: Any,
    action_definitions: ActionDefinitionStore,
    *,
    check_hash: bool,
) -> dict[str, Any]:
    if not isinstance(record, dict) or set(record) != _SEQUENCE_KEYS:
        raise RegistryError("Invalid action sequence fields")
    if record["recordType"] != "EXVID_ACTION_SEQUENCE":
        raise RegistryError("Invalid action sequence recordType")
    version = record["recordSchemaVersion"]
    if (
        isinstance(version, bool)
        or not isinstance(version, int)
        or version != ACTION_SEQUENCE_SCHEMA_VERSION
    ):
        raise RegistryError("Unsupported action sequence schema version")
    _validate_id(record["sequenceId"])
    revision = record["sequenceRevision"]
    if isinstance(revision, bool) or not isinstance(revision, int) or revision < 1:
        raise RegistryError("sequenceRevision must be a positive integer")
    _validate_id(record["characterInstanceId"])
    _validate_id(record["characterId"])
    _nonempty(record["assetRevision"], "assetRevision")
    _valid_hash(record["assetSourceSha256"], "assetSourceSha256")

    start = _finite_number(record["startTimeSeconds"], "startTimeSeconds")
    end = _finite_number(record["endTimeSeconds"], "endTimeSeconds")
    if end <= start:
        raise RegistryError("Sequence end time must be after its start time")
    if record["gapBehavior"] != "REST":
        raise RegistryError("Only explicit REST gap behavior is supported")

    body_cues = record["bodyCues"]
    if not isinstance(body_cues, list) or not body_cues:
        raise RegistryError("bodyCues must contain at least one action cue")
    previous_end = start
    for cue in body_cues:
        if not isinstance(cue, dict) or set(cue) != {
            "actionRef",
            "actionHash",
            "actionVersion",
            "startTimeSeconds",
            "endTimeSeconds",
            "parameters",
        }:
            raise RegistryError("Invalid body action cue fields")
        action_ref = _nonempty(cue["actionRef"], "actionRef")
        definition = action_definitions.read(action_ref)
        _valid_hash(cue["actionHash"], "actionHash")
        if (
            cue["actionHash"] != definition["contentHash"]
            or cue["actionVersion"] != definition["actionVersion"]
        ):
            raise RegistryError("Action cue references a stale action definition")
        cue_start = _finite_number(cue["startTimeSeconds"], "body cue start time")
        cue_end = _finite_number(cue["endTimeSeconds"], "body cue end time")
        if cue_start < start or cue_end > end or cue_end <= cue_start:
            raise RegistryError("Body cue must have a positive duration within the sequence")
        if cue_start < previous_end:
            raise RegistryError("Unsupported overlapping or unordered body action cues")
        previous_end = cue_end
        _validate_action_parameters(cue["parameters"], definition)
    if record["bodyCues"] != sorted(
        body_cues, key=lambda cue: cue["startTimeSeconds"]
    ):
        raise RegistryError("Body action cues must be ordered by start time")

    facial_cues = record["facialCues"]
    if not isinstance(facial_cues, list):
        raise RegistryError("facialCues must be a list")
    previous_facial_end: dict[str, float] = {}
    for cue in facial_cues:
        if not isinstance(cue, dict) or set(cue) != {
            "channel",
            "cueId",
            "startTimeSeconds",
            "endTimeSeconds",
        }:
            raise RegistryError("Invalid facial cue fields")
        channel = cue["channel"]
        cue_id = _nonempty(cue["cueId"], "facial cue ID")
        if channel == "expression":
            allowed = _FACIAL_EXPRESSION_IDS
        elif channel == "vowel":
            allowed = _FACIAL_VOWEL_IDS
        else:
            raise RegistryError(f"Unsupported facial cue channel: {channel}")
        if cue_id not in allowed:
            raise RegistryError(f"Unsupported {channel} cue ID: {cue_id}")
        cue_start = _finite_number(cue["startTimeSeconds"], "facial cue start time")
        cue_end = _finite_number(cue["endTimeSeconds"], "facial cue end time")
        if cue_start < start or cue_end > end or cue_end <= cue_start:
            raise RegistryError("Facial cue must have a positive duration within the sequence")
        if cue_start < previous_facial_end.get(channel, start):
            raise RegistryError(f"Overlapping cues on facial channel {channel}")
        previous_facial_end[channel] = cue_end

    template_ref = record["facialTemplateRef"]
    if template_ref is not None:
        _nonempty(template_ref, "facialTemplateRef")
    _canonical_bytes(record)
    if check_hash and record["contentHash"] != _record_hash(record, {"contentHash"}):
        raise RegistryError("Action sequence contentHash mismatch")
    return record


class ActionSequenceStore:
    """Persist immutable sequence records in the existing EXVIDSkill project data."""

    def __init__(self, project_root: str | Path):
        self.records = RigCapabilityStore(project_root)
        self.action_definitions = ActionDefinitionStore(project_root)

    def create(
        self,
        *,
        sequence_id: str,
        sequence_revision: int,
        character_instance_id: str,
        character_id: str,
        asset_revision: str,
        asset_source_sha256: str,
        start_time_seconds: float,
        end_time_seconds: float,
        body_cues: list[dict[str, Any]],
        facial_cues: list[dict[str, Any]] | None = None,
        gap_behavior: str = "REST",
        facial_template_ref: str | None = None,
    ) -> str:
        cues = []
        for cue in body_cues:
            if not isinstance(cue, dict):
                raise RegistryError("Each body action cue must be an object")
            action_ref = _nonempty(cue.get("actionRef"), "actionRef")
            definition = self.action_definitions.read(action_ref)
            parameters = cue.get("parameters", {})
            resolved_parameters = _validate_action_parameters(parameters, definition)
            cue_start = _finite_number(
                cue.get("startTimeSeconds"), "body cue start time"
            )
            cue_end = _finite_number(cue.get("endTimeSeconds"), "body cue end time")
            cues.append(
                {
                    "actionRef": action_ref,
                    "actionHash": definition["contentHash"],
                    "actionVersion": definition["actionVersion"],
                    "startTimeSeconds": cue_start,
                    "endTimeSeconds": cue_end,
                    "parameters": {
                        name: _finite_number(value, f"Action parameter {name}")
                        for name, value in parameters.items()
                    },
                }
            )
            if set(resolved_parameters) != set(definition["parameters"]):
                raise RegistryError("Action parameters could not be resolved")
        record = {
            "recordType": "EXVID_ACTION_SEQUENCE",
            "recordSchemaVersion": ACTION_SEQUENCE_SCHEMA_VERSION,
            "sequenceId": sequence_id,
            "sequenceRevision": sequence_revision,
            "characterInstanceId": character_instance_id,
            "characterId": character_id,
            "assetRevision": asset_revision,
            "assetSourceSha256": asset_source_sha256,
            "startTimeSeconds": start_time_seconds,
            "endTimeSeconds": end_time_seconds,
            "bodyCues": sorted(cues, key=lambda cue: cue["startTimeSeconds"]),
            "facialCues": copy.deepcopy(facial_cues or []),
            "gapBehavior": gap_behavior,
            "facialTemplateRef": facial_template_ref,
            "contentHash": "",
        }
        _validate_sequence_record(record, self.action_definitions, check_hash=False)
        record["contentHash"] = _record_hash(record, {"contentHash"})
        return self.records._write_hashed_record(
            "action-sequences", record["contentHash"], record
        )

    def read(self, reference: str) -> dict[str, Any]:
        record = self.records.read_record(reference)
        return _validate_sequence_record(
            record, self.action_definitions, check_hash=True
        )


class ActionSequenceResolver:
    """Resolve body and independent facial cues from a caller-owned time value."""

    def __init__(self, store: ActionSequenceStore):
        self.store = store

    def resolve(
        self, reference: str, time_seconds: float, *, repeat: bool = False
    ) -> dict[str, Any]:
        sequence = self.store.read(reference)
        caller_time = _finite_number(time_seconds, "evaluation time")
        if not isinstance(repeat, bool):
            raise RegistryError("repeat must be a boolean")
        time_value = caller_time
        if repeat:
            duration = sequence["endTimeSeconds"] - sequence["startTimeSeconds"]
            time_value = sequence["startTimeSeconds"] + (
                (caller_time - sequence["startTimeSeconds"]) % duration
            )
        active_body = None
        if sequence["startTimeSeconds"] <= time_value < sequence["endTimeSeconds"]:
            active_body = next(
                (
                    cue
                    for cue in sequence["bodyCues"]
                    if cue["startTimeSeconds"] <= time_value < cue["endTimeSeconds"]
                ),
                None,
            )
        facial: dict[str, Any] = {}
        if sequence["startTimeSeconds"] <= time_value < sequence["endTimeSeconds"]:
            for cue in sequence["facialCues"]:
                if cue["startTimeSeconds"] <= time_value < cue["endTimeSeconds"]:
                    facial[cue["channel"]] = cue["cueId"]
        return {
            "sequenceId": sequence["sequenceId"],
            "sequenceRevision": sequence["sequenceRevision"],
            "contentHash": sequence["contentHash"],
            "characterInstanceId": sequence["characterInstanceId"],
            "characterId": sequence["characterId"],
            "assetRevision": sequence["assetRevision"],
            "callerTimeSeconds": caller_time,
            "evaluationTimeSeconds": time_value,
            "repeat": repeat,
            "gapBehavior": sequence["gapBehavior"],
            "activeBodyCue": copy.deepcopy(active_body),
            "actionLocalTimeSeconds": (
                time_value - active_body["startTimeSeconds"]
                if active_body is not None
                else 0.0
            ),
            "facialCues": facial,
            "facialTemplateRef": sequence["facialTemplateRef"],
        }


class CharacterExecutionState:
    """Context-local state machine for binding, sequencing, seeking, and release."""

    def __init__(
        self,
        adapter: CharacterAdapterInterface,
        sequence_store: ActionSequenceStore,
        sequence_ref: str,
        *,
        character_instance_id: str,
    ):
        self.adapter = adapter
        self.sequence_store = sequence_store
        self.sequence_ref = sequence_ref
        self.sequence = sequence_store.read(sequence_ref)
        self.character_instance_id = _validate_id(character_instance_id)
        if self.character_instance_id != self.sequence["characterInstanceId"]:
            raise AdapterBindingError("Sequence is bound to a different character instance.")
        self.context_id = uuid4().hex
        self.resolver = ActionSequenceResolver(sequence_store)
        self.contexts: dict[str, AdapterContext] = {}
        self.released = False
        self.active_action = "idle"
        self.evaluation_time_seconds = self.sequence["startTimeSeconds"]
        self.transient_pose: dict[str, Any] = {}

        try:
            character = adapter.registry.resolve(
                self.sequence["characterId"], self.sequence["assetRevision"]
            )
            if character["sourceSha256"] != self.sequence["assetSourceSha256"]:
                raise AdapterBindingError("Sequence character source hash is stale.")
            action_refs = dict.fromkeys(
                cue["actionRef"] for cue in self.sequence["bodyCues"]
            )
            for action_ref in action_refs:
                context = adapter.bind(
                    self.sequence["characterId"],
                    action_ref,
                    revision=self.sequence["assetRevision"],
                )
                if context.asset_source_sha256 != self.sequence["assetSourceSha256"]:
                    adapter.release(context)
                    raise AdapterBindingError("Bound character source hash differs from sequence.")
                self.contexts[action_ref] = context
        except Exception:
            for context in self.contexts.values():
                adapter.release(context)
            self.contexts.clear()
            raise

    @classmethod
    def bind(
        cls,
        adapter: CharacterAdapterInterface,
        sequence_store: ActionSequenceStore,
        sequence_ref: str,
        *,
        character_instance_id: str,
    ) -> "CharacterExecutionState":
        return cls(
            adapter,
            sequence_store,
            sequence_ref,
            character_instance_id=character_instance_id,
        )

    def evaluate(
        self, time_seconds: float, *, repeat: bool = False
    ) -> dict[str, Any]:
        return self._evaluate(time_seconds, operation="EVALUATE", repeat=repeat)

    def seek(self, time_seconds: float, *, repeat: bool = False) -> dict[str, Any]:
        return self._evaluate(time_seconds, operation="SEEK", repeat=repeat)

    def _evaluate(
        self, time_seconds: float, *, operation: str, repeat: bool
    ) -> dict[str, Any]:
        self._require_active()
        resolved = self.resolver.resolve(
            self.sequence_ref, time_seconds, repeat=repeat
        )
        if resolved["contentHash"] != self.sequence["contentHash"]:
            raise AdapterBindingError("Active sequence revision changed after bind.")
        cue = resolved["activeBodyCue"]
        if cue is None:
            body_result = self._rest_result()
            self.active_action = "idle"
        else:
            context = self.contexts.get(cue["actionRef"])
            if context is None:
                raise AdapterBindingError("Active action was not bound to this execution context.")
            body_result = self.adapter.evaluate(
                context,
                resolved["actionLocalTimeSeconds"],
                cue["parameters"],
            )
            self.active_action = body_result["actionId"]
        self.evaluation_time_seconds = resolved["evaluationTimeSeconds"]
        self.transient_pose = copy.deepcopy(body_result["localTransforms"])
        return {
            "operation": operation,
            "contextId": self.context_id,
            "characterInstanceId": self.character_instance_id,
            "characterId": self.sequence["characterId"],
            "assetRevision": self.sequence["assetRevision"],
            "sequenceId": resolved["sequenceId"],
            "sequenceRevision": resolved["sequenceRevision"],
            "activeAction": self.active_action,
            "callerTimeSeconds": resolved["callerTimeSeconds"],
            "evaluationTimeSeconds": self.evaluation_time_seconds,
            "actionLocalTimeSeconds": resolved["actionLocalTimeSeconds"],
            "bodyResult": body_result,
            "transientPose": copy.deepcopy(self.transient_pose),
            "facialCues": resolved["facialCues"],
            "facialTemplateRef": resolved["facialTemplateRef"],
            "rootMotionPolicy": "IN_PLACE",
        }

    def reset(self) -> dict[str, Any]:
        self._require_active()
        reset_results = {}
        for context in self.contexts.values():
            reset_results[context.action_definition_ref] = self.adapter.reset(context)
        self.active_action = "idle"
        self.evaluation_time_seconds = self.sequence["startTimeSeconds"]
        first_action_ref = next(iter(self.contexts))
        reset_result = reset_results[first_action_ref]
        self.transient_pose = copy.deepcopy(reset_result["localTransforms"])
        return {
            "operation": "RESET",
            "contextId": self.context_id,
            "characterInstanceId": self.character_instance_id,
            "characterId": self.sequence["characterId"],
            "assetRevision": self.sequence["assetRevision"],
            "sequenceId": self.sequence["sequenceId"],
            "sequenceRevision": self.sequence["sequenceRevision"],
            "activeAction": "idle",
            "evaluationTimeSeconds": self.evaluation_time_seconds,
            "actionLocalTimeSeconds": 0.0,
            "transientPose": copy.deepcopy(self.transient_pose),
            "facialCues": {},
            "rootMotionPolicy": "IN_PLACE",
        }

    def release(self) -> None:
        if self.released:
            return
        for context in self.contexts.values():
            self.adapter.release(context)
        self.contexts.clear()
        self.transient_pose.clear()
        self.active_action = "released"
        self.released = True

    def _rest_result(self) -> dict[str, Any]:
        first_result = None
        for context in self.contexts.values():
            result = self.adapter.reset(context)
            if first_result is None:
                first_result = (context, result)
        if first_result is None:
            raise AdapterBindingError("No body action context is bound for the sequence.")
        context, result = first_result
        return {
            "characterId": context.character_id,
            "assetRevision": context.asset_revision,
            "actionId": "idle",
            "timeSeconds": 0.0,
            "phase": 0.0,
            "parameters": {},
            "rootMotionPolicy": "IN_PLACE",
            "localTransforms": copy.deepcopy(result["localTransforms"]),
            "worldMatrices": copy.deepcopy(result["worldMatrices"]),
            "reset": True,
        }

    def _require_active(self) -> None:
        if self.released:
            raise AdapterBindingError("Character execution state has been released.")
