"""Deterministic, evidence-bound selective validation planning."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
import re
from typing import Any


VALIDATION_PLANNER_VERSION = 1

VALIDATION_SCOPES = (
    "character_identity_geometry",
    "registry_source_integrity",
    "rig_profile_capability_binding",
    "motion_action_evaluation",
    "action_sequencing",
    "character_state_instance_isolation",
    "facial_expression_vowel_templates",
)

OBLIGATION_STATUSES = {"REQUIRED", "SATISFIED", "NOT_APPLICABLE"}
EVIDENCE_STATUSES = {"PASS", "FAIL", "NOT_TESTED", "STALE"}
_RISK_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_SURFACE_SCOPES = {
    "character_geometry": ("character_identity_geometry",),
    "registry_source": ("registry_source_integrity",),
    "rig_profile": ("rig_profile_capability_binding",),
    "action_definition": ("motion_action_evaluation",),
    "sequence_timing": ("action_sequencing",),
    "character_state": ("character_state_instance_isolation",),
    "facial_templates": ("facial_expression_vowel_templates",),
    "adapter": (
        "rig_profile_capability_binding",
        "motion_action_evaluation",
    ),
}

_SURFACE_RISK = {
    "character_geometry": "HIGH",
    "registry_source": "HIGH",
    "rig_profile": "HIGH",
    "action_definition": "MEDIUM",
    "sequence_timing": "MEDIUM",
    "character_state": "HIGH",
    "facial_templates": "LOW",
    "adapter": "HIGH",
}

_DEPENDENCIES = {
    "character_identity_geometry": (
        "registry_source_integrity",
        "facial_expression_vowel_templates",
    ),
    "registry_source_integrity": ("rig_profile_capability_binding",),
    "rig_profile_capability_binding": ("motion_action_evaluation",),
    "motion_action_evaluation": ("action_sequencing",),
    "action_sequencing": ("character_state_instance_isolation",),
    "character_state_instance_isolation": (),
    "facial_expression_vowel_templates": (),
}

_SCOPE_BINDINGS = {
    "character_identity_geometry": (
        ("source_hashes", ("character_sha256",)),
        ("revisions", ("character",)),
    ),
    "registry_source_integrity": (
        ("source_hashes", ("character_sha256", "registry_sha256")),
        ("revisions", ("character", "registry")),
    ),
    "rig_profile_capability_binding": (
        (
            "source_hashes",
            ("character_sha256", "rig_sha256", "capability_sha256", "adapter_sha256"),
        ),
        ("revisions", ("character", "rig", "capability", "adapter")),
    ),
    "motion_action_evaluation": (
        (
            "source_hashes",
            (
                "character_sha256",
                "rig_sha256",
                "capability_sha256",
                "action_sha256",
                "adapter_sha256",
            ),
        ),
        (
            "revisions",
            ("character", "rig", "capability", "action", "adapter"),
        ),
    ),
    "action_sequencing": (
        (
            "source_hashes",
            (
                "character_sha256",
                "rig_sha256",
                "capability_sha256",
                "action_sha256",
                "adapter_sha256",
                "sequence_sha256",
            ),
        ),
        (
            "revisions",
            ("character", "rig", "capability", "action", "adapter", "sequence"),
        ),
    ),
    "character_state_instance_isolation": (
        (
            "source_hashes",
            (
                "character_sha256",
                "rig_sha256",
                "capability_sha256",
                "action_sha256",
                "adapter_sha256",
                "sequence_sha256",
            ),
        ),
        (
            "revisions",
            (
                "character",
                "rig",
                "capability",
                "action",
                "adapter",
                "sequence",
                "execution",
                "instance",
            ),
        ),
    ),
    "facial_expression_vowel_templates": (
        (
            "source_hashes",
            ("character_sha256", "facial_profile_sha256", "facial_template_sha256"),
        ),
        (
            "revisions",
            ("character", "facial_profile", "facial_template"),
        ),
    ),
}

_TEST_TARGETS = {
    "character_identity_geometry": (
        "exvidskill_registry_candidate/tests/test_registry.py",
    ),
    "registry_source_integrity": (
        "exvidskill_registry_candidate/tests/test_registry.py",
    ),
    "rig_profile_capability_binding": (
        "exvidskill_registry_candidate/tests/test_capability_resolver.py",
    ),
    "motion_action_evaluation": (
        "exvidskill_registry_candidate/tests/test_motion_adapter.py",
        "exvidskill_registry_candidate/tests/test_capability_resolver.py",
    ),
    "action_sequencing": (
        "exvidskill_registry_candidate/tests/test_action_sequencing.py",
    ),
    "character_state_instance_isolation": (
        "exvidskill_registry_candidate/tests/test_action_sequencing.py",
    ),
    "facial_expression_vowel_templates": (
        "exvidskill_registry_candidate/tests/test_facial_core.py",
    ),
}


class ValidationPlannerError(ValueError):
    """Invalid selective-validation plan input."""


class SelectiveValidationPlanner:
    """Plan obligations without running tests or promoting unverified evidence."""

    def __init__(
        self,
        dependency_edges: Mapping[str, Sequence[str]] | None = None,
    ) -> None:
        self.dependencies = {
            scope: set(targets) for scope, targets in _DEPENDENCIES.items()
        }
        if dependency_edges is not None:
            if not isinstance(dependency_edges, Mapping):
                raise ValidationPlannerError("dependency_edges must be a mapping")
            for source, targets in dependency_edges.items():
                if (
                    source not in self.dependencies
                    or not isinstance(targets, Sequence)
                    or isinstance(targets, str)
                ):
                    raise ValidationPlannerError(f"Invalid dependency edge source: {source}")
                for target in targets:
                    if target not in self.dependencies:
                        raise ValidationPlannerError(
                            f"Unknown dependent validation scope: {target}"
                        )
                    self.dependencies[source].add(target)

    def plan(
        self,
        *,
        changed_surfaces: Sequence[str],
        bindings: Mapping[str, Mapping[str, str]],
        evidence: Sequence[Mapping[str, Any]] = (),
        dependencies_certain: bool = True,
    ) -> dict[str, Any]:
        if not isinstance(changed_surfaces, Sequence) or isinstance(changed_surfaces, str):
            raise ValidationPlannerError("changed_surfaces must be a sequence of surface IDs")
        if not isinstance(dependencies_certain, bool):
            raise ValidationPlannerError("dependencies_certain must be a boolean")
        clean_surfaces: list[str] = []
        for surface in changed_surfaces:
            if not isinstance(surface, str) or not surface.strip():
                raise ValidationPlannerError("Changed surface IDs must be non-empty strings")
            surface = surface.strip()
            if surface not in clean_surfaces:
                clean_surfaces.append(surface)
        clean_bindings = self._validate_bindings(bindings)
        clean_evidence = self._validate_evidence(evidence)

        unknown_surfaces = [
            surface for surface in clean_surfaces if surface not in _SURFACE_SCOPES
        ]
        uncertain = not dependencies_certain or bool(unknown_surfaces)
        risk = self._regression_risk(clean_surfaces, uncertain)
        required_scopes = self._impacted_scopes(
            clean_surfaces,
            uncertain=uncertain,
            risk=risk,
        )

        scope_plans = []
        for scope in VALIDATION_SCOPES:
            actual_status, evidence_id, evidence_reason = self._evidence_for_scope(
                scope, clean_bindings, clean_evidence
            )
            if scope in required_scopes:
                obligation = "SATISFIED" if actual_status == "PASS" else "REQUIRED"
                reason = (
                    "Matching PASS evidence is bound to the current relevant sources and revisions."
                    if obligation == "SATISFIED"
                    else evidence_reason
                )
            elif not clean_surfaces and actual_status == "PASS":
                obligation = "SATISFIED"
                reason = "Unchanged source has matching, reusable PASS evidence."
            else:
                obligation = "NOT_APPLICABLE"
                reason = "No changed surface or dependency requires this validation scope."

            scope_plans.append(
                {
                    "scope": scope,
                    "obligation": obligation,
                    "evidenceStatus": actual_status,
                    "evidenceId": evidence_id,
                    "validationTargets": (
                        list(_TEST_TARGETS[scope]) if obligation == "REQUIRED" else []
                    ),
                    "reason": reason,
                }
            )

        unresolved = [
            item
            for item in scope_plans
            if item["obligation"] == "REQUIRED"
            and item["evidenceStatus"] in {"FAIL", "STALE"}
        ]
        missing = [
            item
            for item in scope_plans
            if item["obligation"] == "REQUIRED"
            and item["evidenceStatus"] == "NOT_TESTED"
        ]
        status = "BLOCKED" if unresolved else "VALIDATION_REQUIRED" if missing else "READY"
        selected_targets = list(
            dict.fromkeys(
                target
                for item in scope_plans
                for target in item["validationTargets"]
            )
        )
        return {
            "plannerVersion": VALIDATION_PLANNER_VERSION,
            "status": status,
            "changedSurfaces": clean_surfaces,
            "unknownSurfaces": unknown_surfaces,
            "dependenciesCertain": not uncertain,
            "regressionRisk": risk,
            "requiredScopes": required_scopes,
            "scopes": scope_plans,
            "selectedValidationTargets": selected_targets,
        }

    def _impacted_scopes(
        self,
        surfaces: Sequence[str],
        *,
        uncertain: bool,
        risk: str,
    ) -> list[str]:
        if uncertain:
            return list(VALIDATION_SCOPES)
        impacted = {
            scope
            for surface in surfaces
            for scope in _SURFACE_SCOPES.get(surface, ())
        }
        if risk in {"MEDIUM", "HIGH"}:
            pending = list(impacted)
            while pending:
                current = pending.pop()
                for dependent in self.dependencies[current]:
                    if dependent not in impacted:
                        impacted.add(dependent)
                        pending.append(dependent)
        return [scope for scope in VALIDATION_SCOPES if scope in impacted]

    @staticmethod
    def _regression_risk(surfaces: Sequence[str], uncertain: bool) -> str:
        if uncertain:
            return "HIGH"
        if not surfaces:
            return "LOW"
        risks = [_SURFACE_RISK.get(surface, "HIGH") for surface in surfaces]
        return max(risks, key=_RISK_ORDER.__getitem__)

    @staticmethod
    def _validate_bindings(
        bindings: Mapping[str, Mapping[str, str]],
    ) -> dict[str, dict[str, str]]:
        if not isinstance(bindings, Mapping):
            raise ValidationPlannerError("bindings must be a mapping")
        result: dict[str, dict[str, str]] = {}
        for category in ("source_hashes", "revisions"):
            values = bindings.get(category, {})
            if not isinstance(values, Mapping):
                raise ValidationPlannerError(f"bindings.{category} must be a mapping")
            clean: dict[str, str] = {}
            for key, value in values.items():
                if not isinstance(key, str) or not key or not isinstance(value, str) or not value:
                    raise ValidationPlannerError(
                        f"bindings.{category} keys and values must be non-empty strings"
                    )
                if category == "source_hashes" and not _SHA256.fullmatch(value):
                    raise ValidationPlannerError(
                        f"bindings.source_hashes.{key} must be a lowercase SHA-256 digest"
                    )
                clean[key] = value
            result[category] = clean
        return result

    @staticmethod
    def _validate_evidence(
        evidence: Sequence[Mapping[str, Any]],
    ) -> list[dict[str, Any]]:
        if not isinstance(evidence, Sequence) or isinstance(evidence, (str, bytes)):
            raise ValidationPlannerError("evidence must be a sequence of evidence records")
        result = []
        for index, item in enumerate(evidence):
            if not isinstance(item, Mapping):
                raise ValidationPlannerError(f"evidence[{index}] must be a mapping")
            scope = item.get("scope")
            status = item.get("status")
            if scope not in VALIDATION_SCOPES:
                raise ValidationPlannerError(f"evidence[{index}] has an unknown scope")
            if status not in EVIDENCE_STATUSES:
                raise ValidationPlannerError(f"evidence[{index}] has an invalid status")
            normalized = {"scope": scope, "status": status}
            for category in ("source_hashes", "revisions"):
                values = item.get(category, {})
                if not isinstance(values, Mapping):
                    raise ValidationPlannerError(
                        f"evidence[{index}].{category} must be a mapping"
                    )
                clean_values: dict[str, str] = {}
                for key, value in values.items():
                    if (
                        not isinstance(key, str)
                        or not key
                        or not isinstance(value, str)
                        or not value
                    ):
                        raise ValidationPlannerError(
                            f"evidence[{index}].{category} keys and values must be non-empty strings"
                        )
                    if category == "source_hashes" and not _SHA256.fullmatch(value):
                        raise ValidationPlannerError(
                            f"evidence[{index}].source_hashes.{key} must be a lowercase SHA-256 digest"
                        )
                    clean_values[key] = value
                normalized[category] = clean_values
            evidence_id = item.get("evidence_id")
            if evidence_id is not None and (
                not isinstance(evidence_id, str) or not evidence_id.strip()
            ):
                raise ValidationPlannerError(
                    f"evidence[{index}].evidence_id must be a non-empty string"
                )
            normalized["evidence_id"] = evidence_id
            result.append(normalized)
        return result

    @staticmethod
    def _evidence_for_scope(
        scope: str,
        bindings: dict[str, dict[str, str]],
        evidence: Sequence[dict[str, Any]],
    ) -> tuple[str, str | None, str]:
        candidates = [item for item in evidence if item["scope"] == scope]
        if not candidates:
            return "NOT_TESTED", None, "No evidence was supplied for this required scope."

        binding_spec = dict(_SCOPE_BINDINGS[scope])
        relevant: list[dict[str, Any]] = []
        for item in candidates:
            matches = True
            for category, keys in binding_spec.items():
                current = bindings[category]
                recorded = item[category]
                if any(
                    key not in current
                    or key not in recorded
                    or current[key] != recorded[key]
                    for key in keys
                ):
                    matches = False
                    break
            if matches:
                relevant.append(item)
        if not relevant:
            return (
                "STALE",
                None,
                "Supplied evidence is missing or mismatches a relevant source hash or revision.",
            )
        statuses = {item["status"] for item in relevant}
        if len(statuses) != 1:
            return (
                "STALE",
                None,
                "Conflicting evidence records match the same current source and revision binding.",
            )
        selected = relevant[0]
        return (
            selected["status"],
            selected["evidence_id"],
            f"Current matching evidence reports {selected['status']}.",
        )


def plan_validation(**kwargs: Any) -> dict[str, Any]:
    """Convenience function for one plan using the default dependency graph."""
    planner_options = kwargs.pop("dependency_edges", None)
    return SelectiveValidationPlanner(planner_options).plan(**kwargs)
