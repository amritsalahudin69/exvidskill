from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exvidskill_registry import (
    SelectiveValidationPlanner,
    VALIDATION_SCOPES,
    ValidationPlannerError,
)
from exvidskill_registry.validation_planner import _TEST_TARGETS


SOURCE_HASHES = {
    key: f"{index:064x}"
    for index, key in enumerate(
        (
            "character_sha256",
            "registry_sha256",
            "rig_sha256",
            "capability_sha256",
            "action_sha256",
            "adapter_sha256",
            "sequence_sha256",
            "facial_profile_sha256",
            "facial_template_sha256",
        ),
        start=1,
    )
}
REVISIONS = {
    key: f"{key}-r1"
    for key in (
        "character",
        "registry",
        "rig",
        "capability",
        "action",
        "adapter",
        "sequence",
        "execution",
        "instance",
        "facial_profile",
        "facial_template",
    )
}
BINDINGS = {"source_hashes": SOURCE_HASHES, "revisions": REVISIONS}


def evidence(scope: str, *, status: str = "PASS", overrides=None):
    item = {
        "scope": scope,
        "status": status,
        "evidence_id": f"proof-{scope}",
        "source_hashes": dict(SOURCE_HASHES),
        "revisions": dict(REVISIONS),
    }
    if overrides:
        for key, values in overrides.items():
            item[key].update(values)
    return item


class SelectiveValidationPlannerTests(unittest.TestCase):
    def setUp(self):
        self.planner = SelectiveValidationPlanner()

    def scope(self, plan, name):
        return next(item for item in plan["scopes"] if item["scope"] == name)

    def test_facial_template_change_requires_only_facial_scope(self):
        plan = self.planner.plan(
            changed_surfaces=["facial_templates"],
            bindings=BINDINGS,
        )
        self.assertEqual(plan["requiredScopes"], ["facial_expression_vowel_templates"])
        self.assertEqual(plan["regressionRisk"], "LOW")
        self.assertEqual(plan["status"], "VALIDATION_REQUIRED")
        self.assertEqual(
            self.scope(plan, "motion_action_evaluation")["obligation"],
            "NOT_APPLICABLE",
        )

    def test_rig_profile_change_selects_profile_and_dependent_body_scopes(self):
        plan = self.planner.plan(changed_surfaces=["rig_profile"], bindings=BINDINGS)
        self.assertEqual(
            plan["requiredScopes"],
            [
                "rig_profile_capability_binding",
                "motion_action_evaluation",
                "action_sequencing",
                "character_state_instance_isolation",
            ],
        )
        self.assertEqual(
            self.scope(plan, "facial_expression_vowel_templates")["obligation"],
            "NOT_APPLICABLE",
        )
        self.assertEqual(
            self.scope(plan, "character_identity_geometry")["obligation"],
            "NOT_APPLICABLE",
        )

    def test_action_definition_change_requires_motion_and_downstream_scopes(self):
        plan = self.planner.plan(
            changed_surfaces=["action_definition"],
            bindings=BINDINGS,
        )
        self.assertEqual(
            plan["requiredScopes"],
            [
                "motion_action_evaluation",
                "action_sequencing",
                "character_state_instance_isolation",
            ],
        )
        self.assertEqual(
            self.scope(plan, "registry_source_integrity")["obligation"],
            "NOT_APPLICABLE",
        )

    def test_sequence_timing_change_does_not_require_motion_or_registry(self):
        plan = self.planner.plan(
            changed_surfaces=["sequence_timing"],
            bindings=BINDINGS,
        )
        self.assertEqual(
            plan["requiredScopes"],
            ["action_sequencing", "character_state_instance_isolation"],
        )
        self.assertEqual(
            self.scope(plan, "motion_action_evaluation")["obligation"],
            "NOT_APPLICABLE",
        )
        self.assertEqual(
            self.scope(plan, "registry_source_integrity")["obligation"],
            "NOT_APPLICABLE",
        )

    def test_character_geometry_change_conservatively_reaches_all_scopes(self):
        plan = self.planner.plan(
            changed_surfaces=["character_geometry"],
            bindings=BINDINGS,
        )
        self.assertEqual(plan["requiredScopes"], list(VALIDATION_SCOPES))
        self.assertEqual(plan["regressionRisk"], "HIGH")
        self.assertEqual(plan["status"], "VALIDATION_REQUIRED")

    def test_unchanged_sources_reuse_only_matching_pass_evidence(self):
        items = [evidence(scope) for scope in VALIDATION_SCOPES]
        plan = self.planner.plan(
            changed_surfaces=[],
            bindings=BINDINGS,
            evidence=items,
        )
        self.assertEqual(plan["status"], "READY")
        self.assertEqual(plan["requiredScopes"], [])
        self.assertTrue(
            all(item["obligation"] == "SATISFIED" for item in plan["scopes"])
        )
        self.assertTrue(
            all(item["evidenceStatus"] == "PASS" for item in plan["scopes"])
        )

    def test_missing_and_stale_required_evidence_never_produces_ready(self):
        stale = evidence(
            "motion_action_evaluation",
            overrides={"source_hashes": {"action_sha256": "f" * 64}},
        )
        plan = self.planner.plan(
            changed_surfaces=["action_definition"],
            bindings=BINDINGS,
            evidence=[stale],
        )
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertEqual(
            self.scope(plan, "motion_action_evaluation")["evidenceStatus"],
            "STALE",
        )
        self.assertEqual(
            self.scope(plan, "action_sequencing")["evidenceStatus"],
            "NOT_TESTED",
        )
        self.assertEqual(
            self.scope(plan, "character_state_instance_isolation")["obligation"],
            "REQUIRED",
        )

    def test_uncertain_or_unknown_dependencies_require_all_scopes(self):
        plan = self.planner.plan(
            changed_surfaces=["sequence_timing"],
            bindings=BINDINGS,
            dependencies_certain=False,
        )
        unknown = self.planner.plan(
            changed_surfaces=["unclassified_surface"],
            bindings=BINDINGS,
        )
        self.assertEqual(plan["requiredScopes"], list(VALIDATION_SCOPES))
        self.assertEqual(unknown["requiredScopes"], list(VALIDATION_SCOPES))
        self.assertEqual(unknown["unknownSurfaces"], ["unclassified_surface"])
        self.assertEqual(unknown["status"], "VALIDATION_REQUIRED")

    def test_conflicting_current_evidence_fails_closed(self):
        plan = self.planner.plan(
            changed_surfaces=["facial_templates"],
            bindings=BINDINGS,
            evidence=[
                evidence("facial_expression_vowel_templates", status="PASS"),
                evidence("facial_expression_vowel_templates", status="FAIL"),
            ],
        )
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertEqual(
            self.scope(plan, "facial_expression_vowel_templates")["evidenceStatus"],
            "STALE",
        )

    def test_invalid_dependency_target_is_rejected(self):
        with self.assertRaises(ValidationPlannerError):
            SelectiveValidationPlanner(
                {"action_sequencing": ("not_a_validation_scope",)}
            )

    def test_release_validation_targets_exist(self):
        release_root = Path(__file__).resolve().parents[2]
        for targets in _TEST_TARGETS.values():
            for target in targets:
                with self.subTest(target=target):
                    self.assertTrue((release_root / target).is_file())


if __name__ == "__main__":
    unittest.main()
