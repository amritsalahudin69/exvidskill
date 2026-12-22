"""Local-only HTTP bridge from the visual lab to the existing EXVIDSkill core."""
from __future__ import annotations

import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import sys
import tempfile
from typing import Any
from urllib.parse import urlsplit

LAB_ROOT = Path(__file__).resolve().parent
CANDIDATE_ROOT = LAB_ROOT.parent
REPOSITORY_ROOT = CANDIDATE_ROOT.parents[1]
if str(CANDIDATE_ROOT) not in sys.path:
    sys.path.insert(0, str(CANDIDATE_ROOT))

from exvidskill_registry import (  # noqa: E402
    ADAPTER_ID,
    ADAPTER_VERSION,
    EXPRESSION_LIBRARY,
    LEGACY_EXPRESSION_IDS,
    VISEME_IDS,
    ActionDefinitionStore,
    CharacterRegistry,
    FacialProfileStore,
    ReferenceLocalTransformAdapter,
    RigCapabilityStore,
    create_capability_record,
    create_facial_profile,
    create_rig_profile,
    create_walk_action_definition,
    expression_definition_hash,
    viseme_definition_hash,
    list_expression_definitions,
    list_viseme_definitions,
)
from exvidskill_registry.expression_library import (  # noqa: E402
    EXPRESSION_CONTROL_IDS,
)
from exvidskill_registry.registry import RegistryError  # noqa: E402

PROFILE_PATH = LAB_ROOT / "reference_profile.v1.json"
MAPPING_PATH = LAB_ROOT / "visual_adapter_mapping.v1.json"
CHARACTER_PATH = LAB_ROOT / "reference_character.svg"
RIG_FIXTURE_PATH = CANDIDATE_ROOT / "fixtures" / "rigs" / "facial_reference_alpha.json"
SAMPLE_CUES_PATH = CANDIDATE_ROOT / "fixtures" / "speech" / "sample_viseme_cues.json"
KNOWLEDGE_REFERENCE_PATH = (
    REPOSITORY_ROOT
    / "faceexpretion"
    / "14_boy_obby_adventurer_6contract_v3.html"
)

_FACIAL_TARGETS = {
    "brow_lift": "alpha_brow",
    "eye_open": "alpha_eye",
    "cheek_raise": "alpha_cheek",
    "mouth_curve": "alpha_smile",
    "mouth_aperture": "alpha_aperture",
    "blink_close": "alpha_lid",
    "gaze_x": "alpha_gaze_horizontal",
    "gaze_y": "alpha_gaze_vertical",
}
_FACIAL_SCALES = {
    "brow_lift": 0.35,
    "eye_open": 0.25,
    "cheek_raise": 0.30,
    "mouth_curve": 0.40,
    "mouth_aperture": 0.30,
    "blink_close": 0.50,
    "gaze_x": 0.25,
    "gaze_y": 0.20,
}
_LEGACY_DELTAS = {
    "cool_smile": (0.03, 0.04, 0.20, 0.32, 0.00),
    "adventurous": (0.32, 0.38, 0.10, 0.34, 0.06),
    "happy": (0.16, 0.34, 0.60, 0.75, 0.05),
    "focused": (-0.20, -0.33, -0.02, 0.01, 0.00),
    "surprised": (0.50, 0.75, 0.00, 0.01, 0.70),
    "panicked": (0.60, 0.85, -0.15, -0.30, 0.65),
}
_VISEME_CONTROL_VALUES = {
    "REST": (0.0, 0.0),
    "A": (0.80, 0.35),
    "I": (-0.50, -0.25),
    "U": (-0.60, 0.60),
    "E": (0.20, 0.15),
    "E_PEPET": (0.40, 0.05),
    "O": (-0.10, 0.45),
    "MBP": (0.10, -0.60),
    "FV": (0.45, -0.40),
    "SZ": (0.30, 0.20),
    "TDLN": (-0.25, -0.30),
}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class VisualLabState:
    """Create one isolated development profile and reuse the existing core APIs."""

    def __init__(self, project_root: str | Path | None = None):
        self._temporary: tempfile.TemporaryDirectory[str] | None = None
        if project_root is None:
            self._temporary = tempfile.TemporaryDirectory(
                prefix="exvidskill-visual-lab-"
            )
            self.project_root = Path(self._temporary.name).resolve()
        else:
            self.project_root = Path(project_root).resolve()
            self.project_root.mkdir(parents=True, exist_ok=True)

        self.profile_config = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        self.mapping = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))
        self.character_bytes = CHARACTER_PATH.read_bytes()
        self.rig_bytes = RIG_FIXTURE_PATH.read_bytes()
        self.knowledge_bytes = KNOWLEDGE_REFERENCE_PATH.read_bytes()
        self.sample_cues = json.loads(SAMPLE_CUES_PATH.read_text(encoding="utf-8"))
        self.browser_smoke_evidence: dict[str, Any] | None = None
        self._validate_source_bindings()
        self._register_reference_character()

    def _validate_source_bindings(self) -> None:
        if self.profile_config["recordType"] != "EXVID_VISUAL_LAB_REFERENCE_PROFILE":
            raise RegistryError("Invalid development reference profile type")
        if self.mapping["recordType"] != "EXVID_VISUAL_ADAPTER_MAPPING":
            raise RegistryError("Invalid visual adapter mapping type")
        actual_asset_hash = _sha256(self.character_bytes)
        actual_knowledge_hash = _sha256(self.knowledge_bytes)
        if actual_asset_hash != self.profile_config["geometryAssetSha256"]:
            raise RegistryError("Reference character asset hash mismatch")
        if actual_asset_hash != self.mapping["sourceAssetSha256"]:
            raise RegistryError("Visual adapter mapping references a different character asset")
        if (
            actual_knowledge_hash
            != self.profile_config["readOnlyKnowledgeSha256"]
        ):
            raise RegistryError("Read-only HTML knowledge source hash mismatch")
        if self.mapping["characterId"] != self.profile_config["characterId"]:
            raise RegistryError("Visual mapping and character profile identities differ")

    def _register_reference_character(self) -> None:
        asset_ref = "assets/characters/obby_adventurer_reference.svg"
        rig_ref = "assets/rigs/facial_reference_alpha.json"
        asset_path = self.project_root.joinpath(*Path(asset_ref).parts)
        rig_path = self.project_root.joinpath(*Path(rig_ref).parts)
        asset_path.parent.mkdir(parents=True, exist_ok=True)
        rig_path.parent.mkdir(parents=True, exist_ok=True)
        asset_path.write_bytes(self.character_bytes)
        rig_path.write_bytes(self.rig_bytes)
        rig_doc = json.loads(self.rig_bytes)
        asset_hash = _sha256(self.character_bytes)
        rig_hash = _sha256(self.rig_bytes)
        character_id = self.profile_config["characterId"]
        asset_revision = self.profile_config["assetRevision"]
        body_plan = self.profile_config["bodyPlan"]

        self.registry = CharacterRegistry(self.project_root)
        self.records = RigCapabilityStore(self.project_root)
        self.facial_profiles = FacialProfileStore(self.project_root)
        self.actions = ActionDefinitionStore(self.project_root)

        rig_profile = create_rig_profile(
            character_id=character_id,
            asset_revision=asset_revision,
            asset_source_sha256=asset_hash,
            body_plan=body_plan,
            rig_mode=self.profile_config["rigMode"],
            control_map={
                "propulsion_left": "alpha_stride_a",
                "propulsion_right": "alpha_stride_b",
            },
            axes=rig_doc["axes"],
            units=rig_doc["units"],
            origin=rig_doc["origin"],
            contact_profile=None,
            rig_source_ref=rig_ref,
            rig_source_sha256=rig_hash,
        )
        rig_profile_ref = self.records.write_rig_profile(rig_profile)

        controls = {
            semantic_id: {
                "rigControlId": _FACIAL_TARGETS[semantic_id],
                "owner": (
                    "emotion"
                    if semantic_id in EXPRESSION_CONTROL_IDS
                    else "blink"
                    if semantic_id == "blink_close"
                    else "gaze"
                ),
                "neutralValue": 0.0,
                "minValue": -1.0,
                "maxValue": 1.0,
                "scale": _FACIAL_SCALES[semantic_id],
            }
            for semantic_id in _FACIAL_TARGETS
        }
        expression_mappings: dict[str, dict[str, Any]] = {}
        for expression_id, definition in EXPRESSION_LIBRARY.items():
            mapping: dict[str, Any] = {
                "definitionHash": expression_definition_hash(expression_id)
            }
            if expression_id in LEGACY_EXPRESSION_IDS:
                mapping["controlDeltas"] = dict(
                    zip(
                        EXPRESSION_CONTROL_IDS,
                        _LEGACY_DELTAS[expression_id],
                    )
                )
            expression_mappings[expression_id] = mapping

        viseme_mappings = {
            viseme_id: {
                "definitionHash": viseme_definition_hash(viseme_id),
                "controlValues": dict(
                    zip(
                        ("mouth_curve", "mouth_aperture"),
                        _VISEME_CONTROL_VALUES[viseme_id],
                    )
                ),
                "requiredControls": ["mouth_curve", "mouth_aperture"],
                "approximation": (
                    None
                    if viseme_id == "REST"
                    else "fixed vector adapter calibration; not phoneme or lip-sync evidence"
                ),
                "evidenceRefs": [],
            }
            for viseme_id in VISEME_IDS
        }
        facial_profile = create_facial_profile(
            character_id=character_id,
            asset_revision=asset_revision,
            asset_source_sha256=asset_hash,
            body_plan=body_plan,
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=[
                {"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}
            ],
            channel_status={
                "emotion": "SUPPORTED",
                "blink": "SUPPORTED",
                "gaze": "SUPPORTED",
                "speech": "SUPPORTED",
            },
            controls=controls,
            expression_mappings=expression_mappings,
            speech_control_mask=[
                _FACIAL_TARGETS["mouth_curve"],
                _FACIAL_TARGETS["mouth_aperture"],
            ],
            evidence_refs=[],
            supported_visemes=list(VISEME_IDS),
            required_speech_controls=["mouth_curve", "mouth_aperture"],
            neutral_mouth_pose={
                "mouth_curve": 0.0,
                "mouth_aperture": 0.0,
            },
            viseme_mappings=viseme_mappings,
        )
        facial_profile_ref = self.facial_profiles.write(facial_profile)

        action_definition = create_walk_action_definition()
        action_ref = self.actions.write(action_definition)
        capability = create_capability_record(
            character_id=character_id,
            asset_revision=asset_revision,
            asset_source_sha256=asset_hash,
            body_plan=body_plan,
            rig_profile_hash=rig_profile["contentHash"],
            adapter_compatibility=[
                {"adapterId": ADAPTER_ID, "versions": [ADAPTER_VERSION]}
            ],
            actions=[
                {
                    "actionId": action_definition["actionId"],
                    "status": "SUPPORTED",
                    "requiredRigControls": list(
                        action_definition["requiredRigControls"]
                    ),
                    "parameters": {
                        name: {
                            "type": "number",
                            "min": specification["min"],
                            "max": specification["max"],
                            "required": False,
                        }
                        for name, specification in action_definition[
                            "parameters"
                        ].items()
                    },
                    "rootMotionPolicy": action_definition["rootMotionPolicy"],
                }
            ],
            facial_profile_ref=facial_profile_ref,
        )
        capability_ref = self.records.write_capability_record(capability)
        self.registry.register_asset(
            asset_ref,
            character_id=character_id,
            asset_revision=asset_revision,
            body_plan=body_plan,
            provenance={
                "source": "PEO-05F.4 development visual reference profile",
            },
            rig_ref=rig_profile_ref,
            capability_ref=capability_ref,
        )
        self.adapter = ReferenceLocalTransformAdapter(self.registry)
        self.context = self.adapter.bind(character_id, action_ref)
        self.asset_hash = asset_hash
        self.rig_hash = rig_hash
        self.facial_profile_hash = facial_profile["contentHash"]
        self.capability_hash = capability["contentHash"]
        self.action_definition_ref = action_ref

    def identity(self) -> dict[str, Any]:
        current_asset = _sha256(
            self.project_root.joinpath(
                "assets", "characters", "obby_adventurer_reference.svg"
            ).read_bytes()
        )
        current_rig = _sha256(
            self.project_root.joinpath(
                "assets", "rigs", "facial_reference_alpha.json"
            ).read_bytes()
        )
        return {
            "characterId": self.profile_config["characterId"],
            "assetRevision": self.profile_config["assetRevision"],
            "assetSourceSha256": self.asset_hash,
            "rigSourceSha256": self.rig_hash,
            "facialProfileHash": self.facial_profile_hash,
            "capabilityRecordHash": self.capability_hash,
            "visualMappingId": self.mapping["mappingId"],
            "visualMappingVersion": self.mapping["mappingVersion"],
            "visualMappingSha256": _sha256(MAPPING_PATH.read_bytes()),
            "knowledgeReferenceSha256": _sha256(self.knowledge_bytes),
            "sourceIntegrity": (
                current_asset == self.asset_hash and current_rig == self.rig_hash
            ),
            "runtimeVerification": "NOT_PROVIDED",
            "profileStatus": "DEVELOPMENT_ONLY",
        }

    def catalog(self) -> dict[str, Any]:
        return {
            "characterId": self.profile_config["characterId"],
            "expressions": list_expression_definitions(),
            "visemes": list_viseme_definitions(),
            "actions": ["rest", "walk"],
            "sampleCueSet": self.sample_cues,
            "visualMapping": self.mapping,
        }

    def evaluate(self, request: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(request, dict):
            raise RegistryError("Evaluation request must be an object")
        allowed = {
            "action",
            "timeSeconds",
            "parameters",
            "expressionId",
            "intensity",
            "transition",
            "blink",
            "gaze",
            "speechCues",
        }
        if set(request) - allowed:
            raise RegistryError("Evaluation request contains unknown fields")
        action = request.get("action", "rest")
        if action == "walk":
            body_result = self.adapter.evaluate(
                self.context,
                request.get("timeSeconds", 0.0),
                request.get("parameters"),
            )
        elif action == "rest":
            body_result = self.adapter.reset(self.context)
        else:
            raise RegistryError(f"Unsupported visual lab action: {action}")

        facial_result = self.adapter.evaluate_facial(
            self.context,
            request.get("timeSeconds", 0.0),
            expression_id=request.get("expressionId", "neutral"),
            intensity=request.get("intensity", 1.0),
            transition=request.get("transition"),
            blink=request.get("blink"),
            gaze=request.get("gaze"),
            speech_cues=request.get("speechCues"),
        )
        return {
            **facial_result,
            "action": action,
            "bodyResult": body_result,
            "identity": self.identity(),
        }

    def record_browser_smoke(self, evidence: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(evidence, dict):
            raise RegistryError("Browser smoke evidence must be an object")
        required = {
            "status",
            "checks",
            "consoleErrors",
            "identityBefore",
            "identityAfter",
            "evaluationCalls",
            "failure",
        }
        if set(evidence) != required:
            raise RegistryError("Browser smoke evidence has invalid fields")
        checks = evidence["checks"]
        console_errors = evidence["consoleErrors"]
        if (
            not isinstance(checks, list)
            or not checks
            or any(
                not isinstance(check, dict)
                or set(check) != {"name", "passed"}
                or not isinstance(check["name"], str)
                or not isinstance(check["passed"], bool)
                for check in checks
            )
        ):
            raise RegistryError("Browser smoke checks must have a name and boolean result")
        if not isinstance(console_errors, list) or any(
            not isinstance(error, str) for error in console_errors
        ):
            raise RegistryError("Browser console error list is invalid")
        if evidence["failure"] is not None and not isinstance(evidence["failure"], str):
            raise RegistryError("Browser smoke failure detail must be a string or null")
        before = evidence["identityBefore"]
        after = evidence["identityAfter"]
        if not isinstance(before, dict) or not isinstance(after, dict):
            raise RegistryError("Browser smoke identity evidence is missing")
        expected_identity = self.identity()
        unchanged = all(
            before.get(key) == after.get(key) == expected_identity[key]
            for key in ("assetSourceSha256", "rigSourceSha256")
        )
        passed = (
            evidence["status"] == "PASS"
            and all(check["passed"] for check in checks)
            and not console_errors
            and unchanged
            and expected_identity["sourceIntegrity"]
        )
        stored = {
            **evidence,
            "status": "PASS" if passed else "FAIL",
            "sourceHashesUnchanged": unchanged,
        }
        self.browser_smoke_evidence = stored
        return {
            "accepted": True,
            "status": stored["status"],
            "sourceHashesUnchanged": unchanged,
        }

    def close(self) -> None:
        if self._temporary is not None:
            self._temporary.cleanup()
            self._temporary = None


class VisualLabHandler(BaseHTTPRequestHandler):
    state: VisualLabState
    _STATIC_FILES = {
        "/": ("lab.html", "text/html; charset=utf-8"),
        "/lab.html": ("lab.html", "text/html; charset=utf-8"),
        "/reference_character.svg": (
            "reference_character.svg",
            "image/svg+xml; charset=utf-8",
        ),
        "/visual_adapter_mapping.v1.json": (
            "visual_adapter_mapping.v1.json",
            "application/json; charset=utf-8",
        ),
    }

    def do_GET(self) -> None:
        route = urlsplit(self.path).path
        if route == "/api/catalog":
            self._send_json(200, self.state.catalog())
            return
        if route == "/api/identity":
            self._send_json(200, self.state.identity())
            return
        if route == "/api/sample-cues":
            self._send_json(200, self.state.sample_cues)
            return
        if route == "/api/browser-smoke":
            self._send_json(
                200,
                self.state.browser_smoke_evidence
                or {"status": "NOT_RUN", "checks": [], "consoleErrors": []},
            )
            return
        static = self._STATIC_FILES.get(route)
        if static is None:
            self._send_json(404, {"error": "Not found"})
            return
        file_name, content_type = static
        content = (LAB_ROOT / file_name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        route = urlsplit(self.path).path
        if route not in {"/api/evaluate", "/api/browser-smoke"}:
            self._send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 1_000_000:
                raise RegistryError("Request body must be between 1 and 1000000 bytes")
            payload = json.loads(self.rfile.read(length))
            result = (
                self.state.evaluate(payload)
                if route == "/api/evaluate"
                else self.state.record_browser_smoke(payload)
            )
        except (RegistryError, ValueError, TypeError, KeyError) as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(200, result)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string: str, *args: Any) -> None:
        print(f"[visual-lab] {self.address_string()} {format_string % args}")


def make_server(
    state: VisualLabState, host: str = "127.0.0.1", port: int = 8765
) -> HTTPServer:
    if host not in {"127.0.0.1", "localhost"}:
        raise ValueError("The visual lab server must bind to localhost only.")

    class BoundVisualLabHandler(VisualLabHandler):
        pass

    BoundVisualLabHandler.state = state
    return HTTPServer((host, port), BoundVisualLabHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    state = VisualLabState()
    server = make_server(state, args.host, args.port)
    print(
        "EXVIDSkill Facial Visual Lab listening on "
        f"http://{args.host}:{args.port}/ (localhost only)"
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Facial Visual Lab.")
    finally:
        server.server_close()
        state.close()


if __name__ == "__main__":
    main()
