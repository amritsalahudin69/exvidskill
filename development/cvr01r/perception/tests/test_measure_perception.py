import hashlib
import json
import pathlib
import sys
import tempfile
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import measure_perception as measure


class MeasurementUtilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        self.sources = self.root / "sources"
        self.sources.mkdir()
        self.front = Image.new("RGB", (64, 64), (220, 220, 220))
        self.side = Image.new("RGB", (64, 64), (220, 220, 220))
        self.back = Image.new("RGB", (64, 64), (220, 220, 220))
        self.front.save(self.sources / "front.png")
        self.side.save(self.sources / "side.png")
        self.back.save(self.sources / "back.png")
        view_defs = []
        for view_id, name, image, provenance in (
            ("front", "front.png", self.front, "OBSERVED_PRIMARY_REFERENCE"),
            ("side_hypothesis", "side.png", self.side, "INFERRED_REFERENCE_NOT_GROUND_TRUTH"),
            ("back_hypothesis", "back.png", self.back, "INFERRED_REFERENCE_NOT_GROUND_TRUTH"),
        ):
            raw = (self.sources / name).read_bytes()
            view_defs.append({
                "id": view_id, "source": name, "width": 64, "height": 64,
                "sourceSha256": hashlib.sha256(raw).hexdigest(),
                "provenance": provenance, "coordinateFrame": "test fixture local pixels"
            })
        self.annotations = {
            "schema": "test", "method": {"semanticInterpretation": "manual test"},
            "views": view_defs,
            "regions": [
                {"id":"front_face_skin","view":"front","label":"face","parent":None,"confidence":"high","color":"#ff0000","contours":[[[5,5],[50,5],[50,50],[5,50]]]},
                {"id":"front_eye_lid_left","view":"front","label":"left eye","parent":"front_face_skin","confidence":"high","color":"#00ff00","contours":[[[12,18],[22,18],[22,24],[12,24]]]},
                {"id":"front_eye_lid_right","view":"front","label":"right eye","parent":"front_face_skin","confidence":"high","color":"#0000ff","contours":[[[32,18],[43,18],[43,24],[32,24]]]},
                {"id":"side_hair","view":"side_hypothesis","label":"side hair","parent":None,"confidence":"low","color":"#ff00ff","contours":[[[10,10],[30,10],[30,40],[10,40]]]},
                {"id":"back_hair","view":"back_hypothesis","label":"back hair","parent":None,"confidence":"low","color":"#ffff00","contours":[[[12,8],[42,8],[42,45],[12,45]]]},
            ],
            "landmarks":[
                {"id":"left_eye","view":"front","label":"left pupil","point":[17,21],"confidence":"high"},
                {"id":"side_tip","view":"side_hypothesis","label":"side nose","point":[30,25],"confidence":"low"},
                {"id":"back_crown","view":"back_hypothesis","label":"back crown","point":[25,9],"confidence":"low"},
            ],
            "relations":[
                {"view":"side_hypothesis","subject":"side_hair","predicate":"inferred_view_of","object":"front_face_skin","evidence":"not aligned"}
            ],
            "occlusions":[], "nonMeasurements":[]
        }
        self.annotation_path = self.root / "annotations.json"
        self.annotation_path.write_text(json.dumps(self.annotations), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_rasterization_reports_source_pixel_metrics_and_separate_frames(self):
        output = self.root / "out"
        result = measure.run(self.annotation_path, self.sources, output)
        data = json.loads((output / "measurements.json").read_text(encoding="utf-8"))
        face = next(item for item in data["regions"] if item["id"] == "front_face_skin")
        side = next(item for item in data["regions"] if item["id"] == "side_hair")
        self.assertEqual(face["boundingBoxPixels"], [5, 5, 46, 46])
        self.assertEqual(face["centroidNormalized"], [round(27.5 / 64, 7), round(27.5 / 64, 7)])
        self.assertEqual(side["view"], "side_hypothesis")
        self.assertEqual(data["relations"][0]["comparison"], "SEMANTIC_ONLY_UNALIGNED")
        self.assertTrue((output / "masks" / "front" / "front_face_skin.png").exists())
        self.assertEqual(result["regionCount"], 5)
        self.assertEqual(result["maskCount"], 5)

    def test_outputs_are_deterministic_for_identical_inputs(self):
        first = self.root / "first"
        second = self.root / "second"
        measure.run(self.annotation_path, self.sources, first)
        measure.run(self.annotation_path, self.sources, second)
        self.assertEqual((first / "measurements.json").read_bytes(), (second / "measurements.json").read_bytes())
        self.assertEqual(
            (first / "masks" / "front" / "front_face_skin.png").read_bytes(),
            (second / "masks" / "front" / "front_face_skin.png").read_bytes(),
        )
        self.assertNotIn("artifact_manifest.json", json.loads((second / "artifact_manifest.json").read_text(encoding="utf-8"))["artifactHashes"])
        before = (second / "artifact_manifest.json").read_bytes()
        measure.run(self.annotation_path, self.sources, second)
        self.assertEqual(before, (second / "artifact_manifest.json").read_bytes())

    def test_source_hash_mismatch_fails_explicitly(self):
        self.annotations["views"][0]["sourceSha256"] = "0" * 64
        self.annotation_path.write_text(json.dumps(self.annotations), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            measure.run(self.annotation_path, self.sources, self.root / "invalid")


if __name__ == "__main__":
    unittest.main()
