"""Versioned renderer-independent facial expression semantics."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from types import MappingProxyType
from typing import Mapping

EXPRESSION_LIBRARY_VERSION = "1.0.0"
NEUTRAL_EXPRESSION_ID = "neutral"
EXPRESSION_CONTROL_IDS = (
    "brow_lift",
    "eye_open",
    "cheek_raise",
    "mouth_curve",
    "mouth_aperture",
)


@dataclass(frozen=True)
class ExpressionDefinition:
    expression_id: str
    category: str
    semantic: str
    control_deltas: tuple[tuple[str, float], ...]
    legacy: bool = False

    def payload(self) -> dict:
        return {
            "expressionId": self.expression_id,
            "libraryVersion": EXPRESSION_LIBRARY_VERSION,
            "category": self.category,
            "semantic": self.semantic,
            "controlDeltas": dict(self.control_deltas),
            "legacy": self.legacy,
        }

    @property
    def definition_hash(self) -> str:
        canonical = json.dumps(
            self.payload(),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def as_record(self) -> dict:
        return {**self.payload(), "definitionHash": self.definition_hash}


def _definition(
    expression_id: str,
    category: str,
    semantic: str,
    values: tuple[float, float, float, float, float],
    *,
    legacy: bool = False,
) -> ExpressionDefinition:
    return ExpressionDefinition(
        expression_id,
        category,
        semantic,
        tuple(zip(EXPRESSION_CONTROL_IDS, values)),
        legacy,
    )


_semantic_rows = (
    ("joyful", "positive", "Open, warm joy.", (0.18, 0.32, 0.62, 0.72, 0.08)),
    ("delighted", "positive", "Strong, bright pleasure.", (0.34, 0.58, 0.82, 0.92, 0.18)),
    ("content", "positive", "Quiet satisfaction.", (0.05, 0.02, 0.24, 0.34, 0.00)),
    ("relieved", "positive", "Tension easing into relief.", (0.12, 0.18, 0.28, 0.26, 0.00)),
    ("grateful", "positive", "Warm appreciation.", (0.22, 0.08, 0.48, 0.52, 0.02)),
    ("sad", "negative", "Low-energy sadness.", (-0.34, -0.20, -0.38, -0.52, 0.00)),
    ("disappointed", "negative", "Expectation falling short.", (-0.24, -0.12, -0.22, -0.36, 0.00)),
    ("frustrated", "negative", "Blocked intent and tension.", (-0.42, -0.30, -0.08, -0.22, 0.02)),
    ("angry", "negative", "Focused high-intensity anger.", (-0.62, -0.12, -0.10, -0.42, 0.10)),
    ("afraid", "negative", "Protective fear response.", (0.42, 0.68, -0.16, -0.24, 0.58)),
    ("surprised", "reaction", "Sudden unexpected event.", (0.48, 0.72, 0.02, 0.02, 0.68)),
    ("shocked", "reaction", "High-intensity surprise.", (0.72, 0.92, -0.04, -0.12, 0.92)),
    ("disgusted", "reaction", "Aversive reaction.", (-0.32, -0.18, -0.20, -0.38, 0.20)),
    ("amused", "reaction", "Light, playful amusement.", (0.24, 0.18, 0.58, 0.62, 0.04)),
    ("focused", "cognitive", "Sustained concentration.", (-0.24, -0.32, -0.02, 0.02, 0.00)),
    ("curious", "cognitive", "Attentive interest.", (0.30, 0.28, 0.08, 0.16, 0.02)),
    ("confused", "cognitive", "Uncertain interpretation.", (0.18, -0.16, -0.04, -0.10, 0.10)),
    ("skeptical", "cognitive", "Questioning disbelief.", (-0.12, -0.28, 0.00, -0.02, -0.04)),
    ("thinking", "cognitive", "Internal deliberation.", (0.08, 0.04, 0.00, 0.02, -0.08)),
    ("friendly", "social", "Welcoming social intent.", (0.18, 0.12, 0.32, 0.48, 0.00)),
    ("confident", "social", "Assured, composed intent.", (0.24, 0.12, 0.28, 0.34, 0.00)),
    ("apologetic", "social", "Regretful social repair.", (-0.22, -0.10, -0.12, -0.32, 0.00)),
    ("empathetic", "social", "Attentive concern for others.", (0.08, -0.04, 0.26, 0.22, 0.00)),
    ("playful", "social", "Teasing, lighthearted intent.", (0.36, 0.20, 0.42, 0.58, 0.16)),
)

_legacy_only_rows = (
    ("cool_smile", "legacy", "Character-specific cool smile preset.", (0.06, 0.02, 0.22, 0.38, 0.00)),
    ("adventurous", "legacy", "Character-specific adventurous preset.", (0.38, 0.42, 0.12, 0.36, 0.08)),
    ("happy", "legacy", "Character-specific happy preset.", (0.20, 0.38, 0.68, 0.84, 0.06)),
    ("panicked", "legacy", "Character-specific panic preset.", (0.64, 0.88, -0.12, -0.32, 0.72)),
)

_definitions = {
    NEUTRAL_EXPRESSION_ID: _definition(
        NEUTRAL_EXPRESSION_ID,
        "baseline",
        "Character-declared neutral facial pose.",
        (0.0, 0.0, 0.0, 0.0, 0.0),
    )
}
_definitions.update(
    {
        expression_id: _definition(expression_id, category, semantic, values)
        for expression_id, category, semantic, values in _semantic_rows
    }
)
_definitions.update(
    {
        expression_id: _definition(
            expression_id, category, semantic, values, legacy=True
        )
        for expression_id, category, semantic, values in _legacy_only_rows
    }
)

SEMANTIC_EXPRESSION_IDS = tuple(row[0] for row in _semantic_rows)
LEGACY_EXPRESSION_IDS = (
    "cool_smile",
    "adventurous",
    "happy",
    "focused",
    "surprised",
    "panicked",
)
EXPRESSION_LIBRARY: Mapping[str, ExpressionDefinition] = MappingProxyType(_definitions)


def get_expression_definition(expression_id: str) -> ExpressionDefinition:
    try:
        return EXPRESSION_LIBRARY[expression_id]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Unknown expression ID: {expression_id!r}") from exc


def expression_definition_hash(expression_id: str) -> str:
    return get_expression_definition(expression_id).definition_hash


def list_expression_definitions() -> tuple[dict, ...]:
    return tuple(
        EXPRESSION_LIBRARY[expression_id].as_record()
        for expression_id in EXPRESSION_LIBRARY
    )
