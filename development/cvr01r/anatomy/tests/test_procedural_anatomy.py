import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "development" / "cvr01r" / "constructive"))
sys.path.insert(0, str(ROOT / "development" / "cvr01r" / "anatomy"))

from procedural_anatomy import (  # noqa: E402
    cvr01_point_to_r1b,
    quadratic_centerline,
    reconcile_cvr01_head_profile,
    sweep_ribbon,
    transform_bound_landmarks,
    world_transforms,
)


class ProceduralAnatomyTests(unittest.TestCase):
    def test_legacy_cvr01_position_transform_accounts_for_mixed_units(self):
        bounds = (280, 40, 780, 1510)
        pivot = (512, 1510)
        transformed = cvr01_point_to_r1b((0.5, 0.875, 0), bounds, pivot, 1470)
        np.testing.assert_allclose(transformed, ((530 - 512) / 1470, 0.875, 0), atol=1e-10)

    def test_legacy_profile_transforms_centers_but_preserves_height_based_width_depth(self):
        profile = {
            "shape": "elliptic_loft",
            "uncertainty": "HIGH",
            "center": [0.5, 0.875, 0],
            "sections": [
                {"center": [0.5, 0.815, 0], "position": 0.815, "width": 0.112, "depth": 0.09}
            ],
        }
        result = reconcile_cvr01_head_profile(profile, (280, 40, 780, 1510), (512, 1510), 1470)
        section = result["sections"][0]
        self.assertAlmostEqual(section["center"][0], 18 / 1470)
        self.assertAlmostEqual(section["widthR1BCharacterHeight"], 0.112)
        self.assertAlmostEqual(section["depthR1BCharacterHeight"], 0.09)
        self.assertTrue(result["coordinateTransformApplied"])

    def test_parent_parameter_moves_dependent_landmarks_without_moving_siblings(self):
        nodes = [
            {"id":"root","parentId":None,"pivotSourcePixels":[0,0]},
            {"id":"face","parentId":"root","pivotSourcePixels":[10,10]},
            {"id":"eye","parentId":"face","pivotSourcePixels":[20,20]},
            {"id":"hair","parentId":"root","pivotSourcePixels":[5,5]},
        ]
        landmarks = {"eye_center":[20,20],"chin":[25,30],"hair_tip":[5,5]}
        bindings = {"eye_center":"eye","chin":"face","hair_tip":"hair"}
        baseline = transform_bound_landmarks(landmarks, bindings, world_transforms(nodes))
        moved = transform_bound_landmarks(
            landmarks,
            bindings,
            world_transforms(nodes, {"face":{"translationPixels":[8,-3]}}),
        )
        np.testing.assert_allclose(moved["eye_center"], np.asarray(baseline["eye_center"]) + (8,-3))
        np.testing.assert_allclose(moved["chin"], np.asarray(baseline["chin"]) + (8,-3))
        np.testing.assert_allclose(moved["hair_tip"], baseline["hair_tip"])

    def test_dependency_cycle_and_unknown_override_are_rejected(self):
        cycle = [
            {"id":"a","parentId":"b","pivotSourcePixels":[0,0]},
            {"id":"b","parentId":"a","pivotSourcePixels":[0,0]},
        ]
        with self.assertRaises(ValueError):
            world_transforms(cycle)
        with self.assertRaises(KeyError):
            world_transforms([{"id":"root","parentId":None,"pivotSourcePixels":[0,0]}], {"missing":{}})

    def test_centerline_and_variable_width_ribbon(self):
        curve = quadratic_centerline((0,0),(5,8),(10,0),samples=21)
        self.assertEqual(curve.shape, (21,2))
        np.testing.assert_allclose(curve[0], (0,0))
        np.testing.assert_allclose(curve[-1], (10,0))
        ribbon = sweep_ribbon(curve, np.linspace(1,3,len(curve)))
        self.assertEqual(ribbon.shape, (42,2))
        self.assertTrue(np.isfinite(ribbon).all())


if __name__ == "__main__":
    unittest.main()
