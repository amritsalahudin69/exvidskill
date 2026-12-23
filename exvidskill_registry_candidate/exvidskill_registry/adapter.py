"""Headless character-adapter interface and local-transform walk reference adapter."""
from __future__ import annotations

from abc import ABC, abstractmethod
import copy
from dataclasses import dataclass, field
import math
from typing import Any

from .action_definitions import ActionDefinitionStore
from .facial import FacialCapabilityResolver, _compose_facial_pose
from .expression_library import NEUTRAL_EXPRESSION_ID
from .profiles import RigCapabilityStore, _hash_file, validate_rig_profile
from .registry import CharacterRegistry, RegistryError
from .resolver import CapabilityResolver

ADAPTER_ID = "exvid.headless.reference"
ADAPTER_VERSION = "1.0.0"
_RIG_SOURCE_KEYS = {
    "recordType",
    "recordSchemaVersion",
    "rigId",
    "bodyPlan",
    "rigMode",
    "axes",
    "units",
    "origin",
    "rotationUnit",
    "nodes",
    "controls",
}
_CHANNELS = {"rotation.x": 0, "rotation.y": 1, "rotation.z": 2}


class AdapterBindingError(RegistryError):
    """The registered character, rig, capability, or action cannot be bound."""


class UnsupportedMotionPolicy(AdapterBindingError):
    """This reference adapter cannot apply the selected world-motion policy."""


@dataclass
class AdapterContext:
    character_id: str
    asset_revision: str
    asset_source_sha256: str
    rig_profile_ref: str
    rig_profile_hash: str
    rig_source_ref: str
    rig_source_sha256: str
    capability_record_hash: str
    action_definition_ref: str
    action_definition_hash: str
    action_definition: dict[str, Any]
    rig_profile: dict[str, Any]
    base_rig: dict[str, Any]
    current_rig: dict[str, Any]
    released: bool = False
    owned_resources: list[Any] = field(default_factory=list)


class CharacterAdapterInterface(ABC):
    """Minimal adapter boundary: bind, evaluate at caller time, reset, release."""

    @abstractmethod
    def bind(
        self,
        character_id: str,
        action_definition_ref: str,
        *,
        revision: str | None = None,
    ) -> AdapterContext:
        raise NotImplementedError

    @abstractmethod
    def evaluate(
        self,
        context: AdapterContext,
        time_seconds: float,
        parameters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError

    def evaluate_facial(
        self,
        context: AdapterContext,
        time_seconds: float,
        *,
        expression_id: str = NEUTRAL_EXPRESSION_ID,
        intensity: float = 1.0,
        transition: dict[str, Any] | None = None,
        blink: dict[str, Any] | None = None,
        gaze: dict[str, Any] | None = None,
        speech_cues: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Optional caller-time facial evaluation with authored semantic cues.

        ``speech_cues=None`` means no speech request; an empty list means a
        request with no active cues. Adapters without facial support stay body-only.
        """
        raise NotImplementedError("This adapter does not implement facial evaluation.")

    @abstractmethod
    def reset(self, context: AdapterContext) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def release(self, context: AdapterContext) -> None:
        raise NotImplementedError


class ReferenceLocalTransformAdapter(CharacterAdapterInterface):
    """Evaluate one in-place cyclic walk action on executable JSON rig hierarchies."""

    adapter_id = ADAPTER_ID
    adapter_version = ADAPTER_VERSION

    def __init__(self, registry: CharacterRegistry):
        self.registry = registry
        self.capability_resolver = CapabilityResolver(registry)
        self.facial_capability_resolver = FacialCapabilityResolver(registry)
        self.records = RigCapabilityStore(registry.project_root)
        self.action_definitions = ActionDefinitionStore(registry.project_root)

    def bind(
        self,
        character_id: str,
        action_definition_ref: str,
        *,
        revision: str | None = None,
    ) -> AdapterContext:
        definition = self.action_definitions.read(action_definition_ref)
        if definition["rootMotionPolicy"] != "IN_PLACE":
            raise UnsupportedMotionPolicy(
                f"Reference adapter supports only IN_PLACE; got {definition['rootMotionPolicy']}."
            )
        if not self._adapter_allowed(
            definition["compatibleAdapters"], self.adapter_id, self.adapter_version
        ):
            raise AdapterBindingError(
                f"Action definition is incompatible with {self.adapter_id}@{self.adapter_version}."
            )

        defaults = {
            name: specification["default"]
            for name, specification in definition["parameters"].items()
        }
        resolution = self.capability_resolver.resolve(
            character_id,
            definition["actionId"],
            adapter_id=self.adapter_id,
            adapter_version=self.adapter_version,
            parameters=defaults,
            revision=revision,
        )
        if not resolution["reusable"]:
            raise AdapterBindingError(
                f"Capability binding rejected ({resolution['status']}): "
                f"{resolution.get('reason', 'no compatible capability')}"
            )
        if resolution["rootMotionPolicy"] != definition["rootMotionPolicy"]:
            raise AdapterBindingError("Action definition and character capability root-motion policies differ.")
        action_capability = resolution["resolvedCapability"]["action"]
        missing_action_controls = (
            set(definition["requiredRigControls"])
            - set(action_capability["requiredRigControls"])
        )
        if missing_action_controls:
            raise AdapterBindingError(
                "Capability declaration omits action controls: "
                + ", ".join(sorted(missing_action_controls))
            )
        if not self._parameters_fit_capability(
            definition["parameters"], action_capability["parameters"]
        ):
            raise AdapterBindingError(
                "Capability parameter bounds do not cover the reusable action definition."
            )

        character = self.registry.resolve(character_id, revision)
        rig_profile = validate_rig_profile(self.records.read_record(character["rigRef"]))
        rig_source_ref = rig_profile.get("rigSourceRef")
        if not rig_source_ref or not rig_profile.get("rigSourceSha256"):
            raise AdapterBindingError(
                "Executable rig source and hash are required for adapter binding."
            )
        _, rig_source_path = self.records.resolve_file(rig_source_ref)
        source_hash_before = _hash_file(rig_source_path)
        rig_document = self.records.read_record(rig_source_ref)
        source_hash_after = _hash_file(rig_source_path)
        if source_hash_before != source_hash_after or source_hash_after != rig_profile["rigSourceSha256"]:
            raise AdapterBindingError("Executable rig source changed or does not match its profile hash.")
        self._validate_rig_document(rig_document, rig_profile)
        self._validate_control_targets(
            rig_document,
            rig_profile["controlMap"],
            definition["requiredRigControls"],
        )
        pose = copy.deepcopy(rig_document)
        return AdapterContext(
            character_id=character["characterId"],
            asset_revision=character["assetRevision"],
            asset_source_sha256=character["sourceSha256"],
            rig_profile_ref=character["rigRef"],
            rig_profile_hash=rig_profile["contentHash"],
            rig_source_ref=rig_source_ref,
            rig_source_sha256=source_hash_after,
            capability_record_hash=resolution["resolvedCapability"]["contentHash"],
            action_definition_ref=action_definition_ref,
            action_definition_hash=definition["contentHash"],
            action_definition=definition,
            rig_profile=rig_profile,
            base_rig=copy.deepcopy(rig_document),
            current_rig=pose,
        )

    def evaluate(
        self,
        context: AdapterContext,
        time_seconds: float,
        parameters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Evaluate optional facial channels at the supplied caller time."""
        self._require_active(context)
        if (
            isinstance(time_seconds, bool)
            or not isinstance(time_seconds, (int, float))
            or not math.isfinite(time_seconds)
        ):
            raise AdapterBindingError("time_seconds must be a finite caller-supplied number.")
        supplied = {} if parameters is None else parameters
        if not isinstance(supplied, dict):
            raise AdapterBindingError("Action parameters must be an object.")
        resolved_parameters = {
            name: specification["default"]
            for name, specification in context.action_definition["parameters"].items()
        }
        resolved_parameters.update(supplied)
        self._assert_binding_current(context, resolved_parameters)

        definition = context.action_definition
        if definition["evaluatorId"] != "cyclic_propulsion_v1":
            raise AdapterBindingError(f"Unsupported evaluator: {definition['evaluatorId']}")
        if definition["rootMotionPolicy"] != "IN_PLACE":
            raise UnsupportedMotionPolicy(
                f"Reference adapter supports only IN_PLACE; got {definition['rootMotionPolicy']}."
            )
        rate = resolved_parameters["rate"]
        amplitude = resolved_parameters["amplitude"]
        phase = ((float(time_seconds) / definition["durationSeconds"]) * rate) % 1.0
        pose = copy.deepcopy(context.base_rig)
        for semantic_control in definition["requiredRigControls"]:
            reference_control = context.rig_profile["controlMap"][semantic_control]
            control = pose["controls"][reference_control]
            angle = amplitude * control["gain"] * math.sin(
                (2.0 * math.pi * phase) + control["phaseOffset"]
            )
            node_transform = pose["nodes"][control["nodePath"]]["localTransform"]
            channel_index = _CHANNELS[control["channel"]]
            node_transform["rotation"][channel_index] = angle
        context.current_rig = pose
        return {
            "characterId": context.character_id,
            "assetRevision": context.asset_revision,
            "actionId": definition["actionId"],
            "actionVersion": definition["actionVersion"],
            "timeSeconds": float(time_seconds),
            "phase": phase,
            "parameters": resolved_parameters,
            "rootMotionPolicy": definition["rootMotionPolicy"],
            "localTransforms": {
                path: copy.deepcopy(node["localTransform"])
                for path, node in pose["nodes"].items()
            },
            "worldMatrices": self._world_matrices(pose),
        }

    def reset(self, context: AdapterContext) -> dict[str, Any]:
        self._require_active(context)
        context.current_rig = copy.deepcopy(context.base_rig)
        return {
            "characterId": context.character_id,
            "reset": True,
            "localTransforms": {
                path: copy.deepcopy(node["localTransform"])
                for path, node in context.current_rig["nodes"].items()
            },
            "worldMatrices": self._world_matrices(context.current_rig),
        }

    def evaluate_facial(
        self,
        context: AdapterContext,
        time_seconds: float,
        *,
        expression_id: str = NEUTRAL_EXPRESSION_ID,
        intensity: float = 1.0,
        transition: dict[str, Any] | None = None,
        blink: dict[str, Any] | None = None,
        gaze: dict[str, Any] | None = None,
        speech_cues: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        self._require_active(context)
        defaults = {
            name: specification["default"]
            for name, specification in context.action_definition["parameters"].items()
        }
        self._assert_binding_current(context, defaults)
        resolution = self.facial_capability_resolver.resolve(
            context.character_id,
            adapter_id=self.adapter_id,
            adapter_version=self.adapter_version,
            revision=context.asset_revision,
        )
        if not resolution["reusable"]:
            raise AdapterBindingError(
                f"Facial capability binding rejected ({resolution['status']}): "
                f"{resolution.get('reason', 'no compatible facial profile')}."
            )
        if (
            resolution["assetSourceSha256"] != context.asset_source_sha256
            or resolution["rigProfileHash"] != context.rig_profile_hash
            or resolution["capabilityRecord"]["contentHash"]
            != context.capability_record_hash
            or resolution["rigProfile"]["rigSourceSha256"]
            != context.rig_source_sha256
        ):
            raise AdapterBindingError(
                "Facial capability does not match the active adapter binding."
            )
        try:
            pose, facial_result = _compose_facial_pose(
                context.base_rig,
                context.current_rig,
                resolution["profile"],
                time_seconds,
                expression_id=expression_id,
                intensity=intensity,
                transition=transition,
                blink=blink,
                gaze=gaze,
                speech_cues=speech_cues,
            )
        except RegistryError as exc:
            raise AdapterBindingError(f"Facial evaluation rejected: {exc}") from exc
        context.current_rig = pose
        return {
            "status": "EVALUATED",
            "characterId": context.character_id,
            "assetRevision": context.asset_revision,
            "facialProfileHash": resolution["facialProfileHash"],
            "profileVersion": resolution["profile"]["profileVersion"],
            "runtimeVerification": "NOT_PROVIDED",
            **facial_result,
            "localTransforms": {
                path: copy.deepcopy(node["localTransform"])
                for path, node in pose["nodes"].items()
            },
            "worldMatrices": self._world_matrices(pose),
        }

    def release(self, context: AdapterContext) -> None:
        if context.released:
            return
        for resource in reversed(context.owned_resources):
            close = getattr(resource, "close", None)
            if callable(close):
                close()
        context.owned_resources.clear()
        context.current_rig.clear()
        context.base_rig.clear()
        context.released = True

    def _assert_binding_current(
        self, context: AdapterContext, parameters: dict[str, Any]
    ) -> None:
        resolution = self.capability_resolver.resolve(
            context.character_id,
            context.action_definition["actionId"],
            adapter_id=self.adapter_id,
            adapter_version=self.adapter_version,
            parameters=parameters,
            revision=context.asset_revision,
        )
        if not resolution["reusable"]:
            raise AdapterBindingError(
                f"Bound character is no longer compatible ({resolution['status']}): "
                f"{resolution.get('reason', 'binding changed')}."
            )
        character = self.registry.resolve(context.character_id, context.asset_revision)
        if (
            character["sourceSha256"] != context.asset_source_sha256
            or character["rigRef"] != context.rig_profile_ref
            or resolution["resolvedCapability"]["contentHash"] != context.capability_record_hash
        ):
            raise AdapterBindingError("Character revision or capability binding changed after bind.")
        rig_profile = validate_rig_profile(self.records.read_record(character["rigRef"]))
        if rig_profile["contentHash"] != context.rig_profile_hash:
            raise AdapterBindingError("Rig profile changed after bind.")
        _, rig_source = self.records.resolve_file(context.rig_source_ref)
        if _hash_file(rig_source) != context.rig_source_sha256:
            raise AdapterBindingError("Executable rig source changed after bind.")
        current_definition = self.action_definitions.read(context.action_definition_ref)
        if current_definition["contentHash"] != context.action_definition_hash:
            raise AdapterBindingError("Action definition changed after bind.")

    @staticmethod
    def _require_active(context: AdapterContext) -> None:
        if context.released:
            raise AdapterBindingError("Adapter context has been released.")

    @staticmethod
    def _adapter_allowed(
        compatible_adapters: list[dict[str, Any]], adapter_id: str, version: str
    ) -> bool:
        return any(
            item["adapterId"] == adapter_id and version in item["versions"]
            for item in compatible_adapters
        )

    @staticmethod
    def _parameters_fit_capability(
        action_parameters: dict[str, dict[str, Any]],
        capability_parameters: dict[str, dict[str, Any]],
    ) -> bool:
        for name, bounds in action_parameters.items():
            capability = capability_parameters.get(name)
            if (
                capability is None
                or capability["type"] != "number"
                or capability["min"] > bounds["min"]
                or capability["max"] < bounds["max"]
            ):
                return False
        return True

    @staticmethod
    def _validate_control_targets(
        rig: dict[str, Any],
        control_map: dict[str, str],
        required_controls: list[str],
    ) -> None:
        nodes = rig["nodes"]
        controls = rig["controls"]
        for semantic in required_controls:
            target_id = control_map[semantic]
            target = controls.get(target_id)
            if target is None:
                raise AdapterBindingError(
                    f"Rig profile control {semantic} maps to missing source control {target_id}."
                )
            if target["nodePath"] not in nodes:
                raise AdapterBindingError(
                    f"Rig control {target_id} targets missing node {target['nodePath']}."
                )

    @staticmethod
    def _validate_rig_document(
        rig: dict[str, Any], profile: dict[str, Any]
    ) -> None:
        required_keys = _RIG_SOURCE_KEYS
        if set(rig) != required_keys:
            raise AdapterBindingError("Reference rig source has invalid fields.")
        if (
            rig["recordType"] != "EXVID_REFERENCE_RIG"
            or isinstance(rig["recordSchemaVersion"], bool)
            or not isinstance(rig["recordSchemaVersion"], int)
            or rig["recordSchemaVersion"] != 1
            or rig["rotationUnit"] != "radian"
        ):
            raise AdapterBindingError("Unsupported reference rig source version or transform convention.")
        if (
            rig["bodyPlan"] != profile["bodyPlan"]
            or rig["rigMode"] != profile["rigMode"]
            or rig["axes"] != profile["axes"]
            or rig["units"] != profile["units"]
            or rig["origin"] != profile["origin"]
        ):
            raise AdapterBindingError("Reference rig metadata does not match its registered rig profile.")
        nodes = rig["nodes"]
        if not isinstance(nodes, dict) or not nodes:
            raise AdapterBindingError("Reference rig nodes must be a non-empty object.")
        roots = []
        for path, node in nodes.items():
            if (
                not isinstance(path, str)
                or not path
                or path.startswith("/")
                or "//" in path
                or any(part in {"", ".", ".."} for part in path.split("/"))
            ):
                raise AdapterBindingError(f"Invalid rig node path: {path}")
            if not isinstance(node, dict) or set(node) != {"parent", "localTransform"}:
                raise AdapterBindingError(f"Invalid rig node record: {path}")
            parent = node["parent"]
            if parent is None:
                roots.append(path)
            elif (
                not isinstance(parent, str)
                or parent not in nodes
                or path.rpartition("/")[0] != parent
            ):
                raise AdapterBindingError(f"Invalid parent hierarchy for rig node: {path}")
            transform = node["localTransform"]
            if not isinstance(transform, dict) or set(transform) != {"position", "rotation"}:
                raise AdapterBindingError(f"Invalid local transform: {path}")
            for channel in ("position", "rotation"):
                vector = transform[channel]
                if (
                    not isinstance(vector, list)
                    or len(vector) != 3
                    or any(
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value)
                        for value in vector
                    )
                ):
                    raise AdapterBindingError(f"{path}.{channel} must be a finite 3-vector.")
        if len(roots) != 1:
            raise AdapterBindingError("Reference rig must have exactly one hierarchy root.")
        for path in nodes:
            seen = set()
            cursor = path
            while cursor is not None:
                if cursor in seen:
                    raise AdapterBindingError(f"Cycle in reference rig hierarchy at {path}.")
                seen.add(cursor)
                cursor = nodes[cursor]["parent"]
        controls = rig["controls"]
        if not isinstance(controls, dict):
            raise AdapterBindingError("Reference rig controls must be an object.")
        for control_id, control in controls.items():
            if not isinstance(control_id, str) or not control_id:
                raise AdapterBindingError("Reference rig control IDs must be non-empty strings.")
            if not isinstance(control, dict) or set(control) != {
                "nodePath", "channel", "phaseOffset", "gain"
            }:
                raise AdapterBindingError(f"Invalid reference control record: {control_id}")
            if (
                not isinstance(control["nodePath"], str)
                or control["nodePath"] not in nodes
                or not isinstance(control["channel"], str)
                or control["channel"] not in _CHANNELS
            ):
                raise AdapterBindingError(f"Invalid target for reference control: {control_id}")
            for numeric in ("phaseOffset", "gain"):
                value = control[numeric]
                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                ):
                    raise AdapterBindingError(f"{control_id}.{numeric} must be finite.")

    @classmethod
    def _world_matrices(cls, rig: dict[str, Any]) -> dict[str, list[list[float]]]:
        nodes = rig["nodes"]
        matrices: dict[str, list[list[float]]] = {}

        def world(path: str) -> list[list[float]]:
            if path in matrices:
                return matrices[path]
            node = nodes[path]
            local = cls._local_matrix(node["localTransform"])
            parent = node["parent"]
            matrix = local if parent is None else cls._multiply(world(parent), local)
            matrices[path] = matrix
            return matrix

        for node_path in nodes:
            world(node_path)
        return matrices

    @staticmethod
    def _local_matrix(transform: dict[str, list[float]]) -> list[list[float]]:
        x, y, z = transform["rotation"]
        cx, sx = math.cos(x), math.sin(x)
        cy, sy = math.cos(y), math.sin(y)
        cz, sz = math.cos(z), math.sin(z)
        rotation = [
            [cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
            [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
            [-sy, cy * sx, cy * cx],
        ]
        px, py, pz = transform["position"]
        return [
            [rotation[0][0], rotation[0][1], rotation[0][2], px],
            [rotation[1][0], rotation[1][1], rotation[1][2], py],
            [rotation[2][0], rotation[2][1], rotation[2][2], pz],
            [0.0, 0.0, 0.0, 1.0],
        ]

    @staticmethod
    def _multiply(left: list[list[float]], right: list[list[float]]) -> list[list[float]]:
        return [
            [
                sum(left[row][index] * right[index][column] for index in range(4))
                for column in range(4)
            ]
            for row in range(4)
        ]
