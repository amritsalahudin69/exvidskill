from __future__ import annotations

import json
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import VisualLabState, make_server


class VisualLabAPITests(unittest.TestCase):
    def setUp(self):
        self.state = VisualLabState()
        self.server = make_server(self.state, port=0)
        self.port = self.server.server_address[1]
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.state.close()

    def get_json(self, path: str) -> dict:
        with urlopen(self.base_url + path, timeout=5) as response:
            self.assertEqual(response.status, 200)
            return json.loads(response.read())

    def post_json(self, path: str, payload: dict) -> dict:
        request = Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=5) as response:
            self.assertEqual(response.status, 200)
            return json.loads(response.read())

    def test_local_page_and_catalog_expose_all_core_definitions(self):
        with urlopen(self.base_url + "/", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertIn(b"Facial Visual Lab", response.read())
        catalog = self.get_json("/api/catalog")
        self.assertEqual(len(catalog["expressions"]), 29)
        self.assertEqual(len(catalog["visemes"]), 11)
        self.assertEqual(catalog["actions"], ["rest", "walk"])
        self.assertEqual(catalog["characterId"], self.state.profile_config["characterId"])

    def test_http_evaluation_calls_body_expression_speech_and_independent_channels(self):
        identity_before = self.get_json("/api/identity")
        catalog = self.get_json("/api/catalog")
        vowel_cues = next(
            sequence["cues"]
            for sequence in catalog["sampleCueSet"]["sequences"]
            if sequence["sequenceId"] == "vowel_and_rest_contrast"
        )
        result = self.post_json(
            "/api/evaluate",
            {
                "action": "walk",
                "timeSeconds": 0.6,
                "parameters": {"rate": 1.0, "amplitude": 0.35},
                "expressionId": "angry",
                "intensity": 0.8,
                "transition": None,
                "blink": {
                    "startTime": 0.4,
                    "durationSeconds": 0.4,
                    "easing": "smoothstep",
                },
                "gaze": {"x": 0.4, "y": -0.2},
                "speechCues": vowel_cues,
            },
        )
        identity_after = self.get_json("/api/identity")
        self.assertEqual(result["status"], "EVALUATED")
        self.assertEqual(result["expressionId"], "angry")
        self.assertEqual(result["activeVisemeId"], "A")
        self.assertEqual(result["runtimeVerification"], "NOT_PROVIDED")
        self.assertEqual(result["gaze"], {"x": 0.4, "y": -0.2})
        self.assertEqual(result["blinkClosure"], 1.0)
        self.assertNotEqual(
            result["localTransforms"]["root/body/left_drive"]["rotation"][0],
            0.0,
        )
        self.assertEqual(
            identity_before["assetSourceSha256"],
            identity_after["assetSourceSha256"],
        )
        self.assertEqual(
            identity_before["rigSourceSha256"],
            identity_after["rigSourceSha256"],
        )
        self.assertTrue(identity_after["sourceIntegrity"])

    def test_explicit_rest_and_absent_speech_preserve_core_composition_semantics(self):
        rest = self.post_json(
            "/api/evaluate",
            {
                "action": "rest",
                "timeSeconds": 0.5,
                "expressionId": "joyful",
                "speechCues": [
                    {
                        "startTime": 0,
                        "endTime": 1,
                        "visemeId": "REST",
                        "transition": {
                            "inSeconds": 0,
                            "outSeconds": 0,
                            "easing": "linear",
                        },
                    }
                ],
            },
        )
        absent = self.post_json(
            "/api/evaluate",
            {
                "action": "rest",
                "timeSeconds": 0.5,
                "expressionId": "joyful",
                "speechCues": None,
            },
        )
        self.assertEqual(rest["localControls"]["mouth_curve"], 0.0)
        self.assertNotEqual(absent["localControls"]["mouth_curve"], 0.0)
        self.assertFalse(absent["speechRequestPresent"])

    def test_invalid_action_or_viseme_request_returns_explicit_client_error(self):
        for payload in (
            {"action": "run", "timeSeconds": 0},
            {
                "action": "rest",
                "timeSeconds": 0.5,
                "speechCues": [
                    {
                        "startTime": 0,
                        "endTime": 1,
                        "visemeId": "UNKNOWN",
                        "transition": {
                            "inSeconds": 0,
                            "outSeconds": 0,
                            "easing": "linear",
                        },
                    }
                ],
            },
        ):
            request = Request(
                self.base_url + "/api/evaluate",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, 400)
            message = json.loads(error.exception.read())["error"]
            self.assertTrue(message)
            error.exception.close()

    def test_server_refuses_non_local_bind_address(self):
        with self.assertRaisesRegex(ValueError, "localhost only"):
            make_server(self.state, host="0.0.0.0", port=0)


if __name__ == "__main__":
    unittest.main()
