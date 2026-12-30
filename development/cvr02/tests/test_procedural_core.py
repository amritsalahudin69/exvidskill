import hashlib
import json
import pathlib
import struct
import sys
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import procedural_core as core


CVR1 = ROOT / "development" / "cvr01" / "results"
REFINEMENT = pathlib.Path(__file__).resolve().parents[1] / "refinement.v1.json"


class ProceduralCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = {
            "source_annotations": core.read_json(CVR1 / "source_annotations.json"),
            "segments": core.read_json(CVR1 / "segments.json"),
            "reference_analysis": core.read_json(CVR1 / "reference_analysis.json"),
            "volumetric_profile": core.read_json(CVR1 / "volumetric_profile.json"),
        }
        cls.refinement = core.read_json(REFINEMENT)

    def test_builds_every_cvr01_segment_with_closed_valid_meshes(self):
        meshes = core.build_character(self.inputs, self.refinement)
        names = {mesh.name for mesh in meshes}
        expected = {segment["id"] for segment in self.inputs["segments"]["segments"]}
        self.assertTrue(expected.issubset(names))
        self.assertTrue({"left_forearm", "right_forearm"}.issubset(names))
        stats = core.validate_meshes(meshes)
        self.assertEqual(len(expected), 21)
        self.assertTrue(all(item["degenerateTriangles"] == 0 for item in stats))
        self.assertTrue(all(item["nonManifoldEdges"] == 0 for item in stats))
        self.assertTrue(all(item["signedVolumeMagnitude"] > 0 for item in stats))
        self.assertTrue(core.validate_attachments(meshes, self.refinement["attachments"]))

    def test_reusable_core_accepts_arbitrary_segment_ids_without_character_hooks(self):
        inputs = {
            "source_annotations": {},
            "segments": {"segments": [{
                "id": "wing_panel",
                "provenance": "OBSERVED",
                "annotations": {"pixelPolygon": [[460, 500], [560, 500], [540, 620], [470, 630]]},
            }]},
            "volumetric_profile": {"profiles": {}},
        }
        refinement = {
            "characterBounds": [280, 40, 780, 1510],
            "centerX": 512,
            "heightPixels": 1470,
            "segments": {"wing_panel": {"method": "rounded_contour_shell", "material": "fabric", "depthCenter": 0.02, "thickness": 0.04}},
        }
        meshes = core.build_character(inputs, refinement)
        self.assertEqual([mesh.name for mesh in meshes], ["wing_panel"])
        self.assertEqual(core.validate_meshes(meshes)[0]["nonManifoldEdges"], 0)

    def test_concave_contour_is_triangulated_without_area_loss(self):
        polygon = [(0, 0), (3, 0), (3, 3), (2, 1), (0, 3)]
        triangles = core.triangulate(polygon)
        self.assertEqual(len(triangles), len(polygon) - 2)
        triangle_area = sum(abs(core.polygon_area([polygon[i] for i in tri])) for tri in triangles)
        self.assertAlmostEqual(triangle_area, abs(core.polygon_area(polygon)), places=8)

    def test_native_glb_is_valid_and_deterministic(self):
        meshes = core.build_character(self.inputs, self.refinement)
        materials = self.refinement["materials"]
        attachments = self.refinement["attachments"]
        with tempfile.TemporaryDirectory() as temp:
            first = pathlib.Path(temp) / "first.glb"
            second = pathlib.Path(temp) / "second.glb"
            core.export_glb(meshes, materials, first, attachments)
            core.export_glb(meshes, materials, second, attachments)
            first_bytes = first.read_bytes()
            second_bytes = second.read_bytes()
            self.assertEqual(hashlib.sha256(first_bytes).digest(), hashlib.sha256(second_bytes).digest())
            magic, version, declared_length = struct.unpack_from("<4sII", first_bytes, 0)
            self.assertEqual(magic, b"glTF")
            self.assertEqual(version, 2)
            self.assertEqual(declared_length, len(first_bytes))
            json_length, json_type = struct.unpack_from("<I4s", first_bytes, 12)
            self.assertEqual(json_type, b"JSON")
            document = json.loads(first_bytes[20:20 + json_length].decode("utf-8"))
            self.assertEqual(len(document["meshes"]), len(meshes))
            self.assertEqual(len(document["nodes"]), len(meshes))
            self.assertTrue(all(accessor["count"] > 0 for accessor in document["accessors"]))
            self.assertEqual(document["extras"]["coordinateSystem"].split(";")[0], "Y-up")
            self.assertTrue(any("children" in node for node in document["nodes"]))

    def test_refinements_bind_immutable_cvr01_images(self):
        front = ROOT / "development" / "cvr01" / "references" / "front.png"
        side = ROOT / "development" / "cvr01" / "references" / "side-back-hypotheses.png"
        self.assertEqual(core.digest(front), self.refinement["sourceBinding"]["front"])
        self.assertEqual(core.digest(side), self.refinement["sourceBinding"]["sideBackHypotheses"])


if __name__ == "__main__":
    unittest.main()
