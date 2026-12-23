"""Renderer-independent resolution of declared rig and action capabilities."""
from __future__ import annotations

import math
from typing import Any

from .profiles import (
    CANONICAL_ACTION_IDS,
    RigCapabilityStore,
    _read_runtime_artifact,
    _hash_file,
    capability_definition_hash,
    validate_capability_record,
    validate_evidence_record,
    validate_rig_profile,
)
from .registry import CharacterRegistry, RegistryError, _nonempty


class CapabilityResolver:
    """Resolve declarations and bound evidence without evaluating motion."""

    def __init__(self, registry: CharacterRegistry):
        self.registry = registry
        self.store = RigCapabilityStore(registry.project_root)

    def resolve(
        self,
        character_id: str,
        action_id: str,
        *,
        adapter_id: str,
        adapter_version: str,
        parameters: dict[str, Any] | None = None,
        revision: str | None = None,
    ) -> dict[str, Any]:
        try:
            action_id = _nonempty(action_id, "action_id")
            adapter_id = _nonempty(adapter_id, "adapter_id")
            adapter_version = _nonempty(adapter_version, "adapter_version")
        except RegistryError as exc:
            return self._failure(
                "INVALID_REQUEST",
                str(exc),
                "Provide non-empty canonical action and adapter identifiers.",
            )
        if action_id not in CANONICAL_ACTION_IDS:
            return self._failure(
                "INVALID_ACTION_ID",
                f"Not in Universal Motion v1.1.0 vocabulary: {action_id}",
                "Use a canonical action ID or request a separately governed vocabulary change.",
            )
        parameters = {} if parameters is None else parameters
        if not isinstance(parameters, dict):
            return self._failure(
                "INVALID_ACTION_PARAMETERS",
                "parameters must be an object",
                "Provide only parameters declared by the capability record.",
            )
        if any(not isinstance(key, str) for key in parameters):
            return self._failure(
                "INVALID_ACTION_PARAMETERS",
                "Parameter names must be strings.",
                "Provide only parameters declared by the capability record.",
            )

        character = self.registry.resolve(character_id, revision)
        base = {
            "characterId": character["characterId"],
            "assetRevision": character["assetRevision"],
            "assetSourceSha256": character["sourceSha256"],
            "actionId": action_id,
            "declaration": "UNKNOWN",
            "structuralCompatibility": "NOT_CHECKED",
            "runtimeVerification": "NOT_CHECKED",
            "reusable": False,
            "rootMotionPolicy": None,
            "recommendation": None,
        }
        if character["sourceStatus"] != "CURRENT":
            return {
                **base,
                "status": "STALE_ASSET_SOURCE",
                "reason": f"Canonical asset source status is {character['sourceStatus']}.",
                "recommendation": (
                    "Inspect the source and, if approved, append a new character revision; "
                    "do not overwrite the registered revision."
                ),
            }
        if not character["rigRef"]:
            return {
                **base,
                "status": "MISSING_RIG_PROFILE",
                "reason": "This asset revision has no registered rig-profile reference.",
                "recommendation": "Declare the actual rig profile; do not generate or rebuild a rig automatically.",
            }
        if not character["capabilityRef"]:
            return {
                **base,
                "status": "MISSING_CAPABILITY_RECORD",
                "reason": "This asset revision has no registered capability-record reference.",
                "recommendation": "Declare action support against the actual rig and adapter.",
            }

        try:
            rig_profile = validate_rig_profile(self.store.read_record(character["rigRef"]))
        except FileNotFoundError:
            return {
                **base,
                "status": "MISSING_RIG_PROFILE",
                "reason": f"Rig profile is missing: {character['rigRef']}",
                "recommendation": "Restore the referenced immutable profile or register an approved profile revision.",
            }
        except RegistryError as exc:
            return {
                **base,
                "status": "INVALID_RIG_PROFILE",
                "reason": str(exc),
                "recommendation": "Repair the profile source and register a new immutable profile; do not alter the canonical asset.",
            }
        if not self._profile_matches_character(rig_profile, character):
            return {
                **base,
                "status": "STALE_RIG_PROFILE",
                "reason": "Rig profile identity, asset revision, source hash, or body plan does not match.",
                "recommendation": "Create a rig profile bound to this approved asset revision.",
            }
        if rig_profile["profileVersion"] != 1:
            return {
                **base,
                "status": "UNSUPPORTED_RIG_PROFILE_VERSION",
                "reason": f"Rig profile version {rig_profile['profileVersion']} is not supported by this resolver.",
                "recommendation": "Use a supported profile version or update the resolver through a separately reviewed change.",
            }
        if rig_profile.get("rigSourceRef") is not None:
            try:
                _, rig_source = self.store.resolve_file(rig_profile["rigSourceRef"])
            except FileNotFoundError:
                return {
                    **base,
                    "status": "STALE_RIG_SOURCE",
                    "reason": "Referenced executable rig source is missing.",
                    "recommendation": "Restore the exact rig source or register a new approved rig profile.",
                }
            except RegistryError as exc:
                return {
                    **base,
                    "status": "INVALID_RIG_SOURCE",
                    "reason": str(exc),
                    "recommendation": "Correct the project-local rig source reference.",
                }
            if _hash_file(rig_source) != rig_profile["rigSourceSha256"]:
                return {
                    **base,
                    "status": "STALE_RIG_SOURCE",
                    "reason": "Executable rig source hash no longer matches the bound profile.",
                    "recommendation": "Inspect the change and register an approved rig-profile revision.",
                }

        try:
            capability = validate_capability_record(
                self.store.read_record(character["capabilityRef"])
            )
        except FileNotFoundError:
            return {
                **base,
                "status": "MISSING_CAPABILITY_RECORD",
                "reason": f"Capability record is missing: {character['capabilityRef']}",
                "recommendation": "Restore the referenced immutable capability record or register a new version.",
            }
        except RegistryError as exc:
            return {
                **base,
                "status": "INVALID_CAPABILITY_RECORD",
                "reason": str(exc),
                "recommendation": "Correct the capability record and recompute its hashes; do not change the asset.",
            }
        if not self._capability_matches_character(capability, character):
            return {
                **base,
                "status": "STALE_CAPABILITY_RECORD",
                "reason": "Capability record identity, asset revision, source hash, or body plan does not match.",
                "recommendation": "Register a capability record bound to this character revision.",
            }
        if capability["capabilityVersion"] != 1:
            return {
                **base,
                "status": "UNSUPPORTED_CAPABILITY_VERSION",
                "reason": f"Capability version {capability['capabilityVersion']} is not supported by this resolver.",
                "recommendation": "Use a supported capability version or update the resolver through a separately reviewed change.",
            }
        if capability["rigProfileHash"] != rig_profile["contentHash"]:
            return {
                **base,
                "status": "STALE_CAPABILITY_RECORD",
                "reason": "Capability record references a different rig-profile content hash.",
                "recommendation": "Regenerate the capability declaration against the current rig profile.",
            }

        action = next(
            (item for item in capability["actions"] if item["actionId"] == action_id),
            None,
        )
        if action is None:
            return {
                **base,
                "status": "ACTION_UNDECLARED",
                "reason": f"No declaration exists for canonical action {action_id}.",
                "recommendation": "Declare or explicitly reject this action after checking the character's actual body plan.",
            }
        base = {
            **base,
            "declaration": action["status"],
            "rootMotionPolicy": action["rootMotionPolicy"],
            "rigProfile": {
                "profileVersion": rig_profile["profileVersion"],
                "contentHash": rig_profile["contentHash"],
                "bodyPlan": rig_profile["bodyPlan"],
                "rigMode": rig_profile["rigMode"],
                "controlMap": rig_profile["controlMap"],
                "axes": rig_profile["axes"],
                "units": rig_profile["units"],
                "origin": rig_profile["origin"],
                "contactProfile": rig_profile["contactProfile"],
            },
            "resolvedCapability": {
                "capabilityVersion": capability["capabilityVersion"],
                "contentHash": capability["contentHash"],
                "capabilityDefinitionHash": capability["capabilityDefinitionHash"],
                "action": action,
                "compatibleAdapters": capability["adapterCompatibility"],
            },
        }
        if action["status"] != "SUPPORTED":
            return {
                **base,
                "status": "ACTION_UNSUPPORTED",
                "reason": action["reason"],
                "recommendation": (
                    "Keep the action unavailable, or extend only the missing capability/adapter "
                    "after verifying that the existing rig supports it."
                ),
            }

        if not self._adapter_compatible(
            capability["adapterCompatibility"], adapter_id, adapter_version
        ):
            return {
                **base,
                "status": "INCOMPATIBLE_ADAPTER",
                "reason": f"{adapter_id}@{adapter_version} is not declared compatible.",
                "recommendation": "Reuse a listed adapter version or add compatibility only after adapter evidence.",
            }

        controls = set(rig_profile["controlMap"])
        missing_controls = [
            control for control in action["requiredRigControls"] if control not in controls
        ]
        if missing_controls:
            return {
                **base,
                "status": "MISSING_REQUIRED_CONTROL",
                "missingRigControls": missing_controls,
                "structuralCompatibility": "INCOMPATIBLE",
                "reason": "Required declared controls are absent from the rig profile control map.",
                "recommendation": (
                    "Inspect the real rig; extend its mapping or adapter if supported, otherwise "
                    "request an approved rig revision. Do not rebuild geometry automatically."
                ),
            }
        parameter_error = self._check_parameters(action["parameters"], parameters)
        if parameter_error:
            return {
                **base,
                "status": "INVALID_ACTION_PARAMETERS",
                "structuralCompatibility": "COMPATIBLE",
                "reason": parameter_error,
                "recommendation": "Use values inside declared bounds or request an approved capability revision.",
            }

        evidence_status, evidence_reason = self._evidence_status(
            action.get("validationEvidence"),
            character,
            rig_profile,
            capability,
            action_id,
            adapter_id,
            adapter_version,
        )
        if evidence_status in {"STALE", "INVALID", "FAILED"}:
            return {
                **base,
                "status": "STALE_EVIDENCE" if evidence_status == "STALE" else "EVIDENCE_NOT_VERIFIED",
                "structuralCompatibility": "COMPATIBLE",
                "runtimeVerification": evidence_status,
                "reason": evidence_reason,
                "recommendation": "Re-run and register evidence bound to this exact asset, rig, capability, action, and adapter.",
            }
        if evidence_status == "VERIFIED":
            return {
                **base,
                "status": "RESOLVED_VERIFIED",
                "structuralCompatibility": "COMPATIBLE",
                "runtimeVerification": "VERIFIED",
                "reusable": True,
                "evidence": evidence_reason,
                "reason": "Declared action, rig mapping, adapter, and bound evidence are compatible.",
            }
        return {
            **base,
            "status": "RESOLVED_DECLARATION",
            "structuralCompatibility": "COMPATIBLE",
            "runtimeVerification": "NOT_PROVIDED",
            "reusable": True,
            "reason": "Declaration and structural metadata are compatible; runtime conformance is unverified.",
        }

    @staticmethod
    def _profile_matches_character(profile: dict[str, Any], character: dict[str, Any]) -> bool:
        return all(
            profile[key] == expected
            for key, expected in (
                ("characterId", character["characterId"]),
                ("assetRevision", character["assetRevision"]),
                ("assetSourceSha256", character["sourceSha256"]),
                ("bodyPlan", character["bodyPlan"]),
            )
        )

    @staticmethod
    def _capability_matches_character(
        capability: dict[str, Any], character: dict[str, Any]
    ) -> bool:
        return all(
            capability[key] == expected
            for key, expected in (
                ("characterId", character["characterId"]),
                ("assetRevision", character["assetRevision"]),
                ("assetSourceSha256", character["sourceSha256"]),
                ("bodyPlan", character["bodyPlan"]),
            )
        )

    @staticmethod
    def _adapter_compatible(
        declarations: list[dict[str, Any]], adapter_id: str, adapter_version: str
    ) -> bool:
        return any(
            declaration["adapterId"] == adapter_id
            and adapter_version in declaration["versions"]
            for declaration in declarations
        )

    @staticmethod
    def _check_parameters(
        declarations: dict[str, dict[str, Any]], supplied: dict[str, Any]
    ) -> str | None:
        if set(supplied) - set(declarations):
            return f"Undeclared parameters: {sorted(set(supplied) - set(declarations))}"
        for name, declaration in declarations.items():
            if name not in supplied:
                if declaration["required"]:
                    return f"Required parameter is missing: {name}"
                continue
            value = supplied[name]
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                return f"Parameter must be a finite number: {name}"
            if value < declaration["min"] or value > declaration["max"]:
                return (
                    f"Parameter {name}={value} is outside "
                    f"[{declaration['min']}, {declaration['max']}]"
                )
        return None

    def _evidence_status(
        self,
        reference: dict[str, str] | None,
        character: dict[str, Any],
        rig_profile: dict[str, Any],
        capability: dict[str, Any],
        action_id: str,
        adapter_id: str,
        adapter_version: str,
    ) -> tuple[str, Any]:
        if reference is None:
            return "NOT_PROVIDED", ""
        try:
            evidence = validate_evidence_record(self.store.read_record(reference["recordRef"]))
            artifact_ref, artifact_path = self.store.resolve_file(evidence["artifactRef"])
            if _hash_file(artifact_path) != evidence["artifactSha256"]:
                return "STALE", "Evidence artifact hash no longer matches its recorded hash."
            artifact, _ = _read_runtime_artifact(self.store, evidence["artifactRef"])
        except FileNotFoundError:
            return "STALE", "Referenced validation evidence or its artifact is missing."
        except RegistryError as exc:
            return "INVALID", str(exc)
        if any(
            artifact[key] != evidence[key]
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
            return "STALE", "Runtime artifact contents do not match the registered evidence record."
        expected = {
            "recordHash": reference["recordHash"],
            "characterId": character["characterId"],
            "assetRevision": character["assetRevision"],
            "assetSourceSha256": character["sourceSha256"],
            "rigProfileHash": rig_profile["contentHash"],
            "capabilityDefinitionHash": capability_definition_hash(capability),
            "actionId": action_id,
            "adapterId": adapter_id,
            "adapterVersion": adapter_version,
        }
        if any(evidence[key] != value for key, value in expected.items()):
            return "STALE", "Evidence binding does not match the resolved asset, rig, capability, action, or adapter."
        if evidence["result"] != "PASS":
            return "FAILED", f"Bound runtime evidence reports {evidence['result']}."
        return "VERIFIED", {
            "recordRef": reference["recordRef"],
            "artifactRef": artifact_ref,
            "verifier": evidence["verifier"],
            "runtimeVersion": evidence["runtimeVersion"],
            "verifiedAt": evidence["verifiedAt"],
            "evidenceRecordHash": evidence["recordHash"],
        }

    @staticmethod
    def _failure(status: str, reason: str, recommendation: str) -> dict[str, Any]:
        return {
            "status": status,
            "declaration": "UNKNOWN",
            "structuralCompatibility": "NOT_CHECKED",
            "runtimeVerification": "NOT_CHECKED",
            "reusable": False,
            "rootMotionPolicy": None,
            "reason": reason,
            "recommendation": recommendation,
        }
