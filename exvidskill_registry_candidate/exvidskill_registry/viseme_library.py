"""Versioned renderer-independent speech-viseme semantics."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from types import MappingProxyType
from typing import Mapping

VISEME_LIBRARY_VERSION = "1.0.0"
VISEME_IDS = (
    "REST",
    "A",
    "I",
    "U",
    "E",
    "E_PEPET",
    "O",
    "MBP",
    "FV",
    "SZ",
    "TDLN",
)


@dataclass(frozen=True)
class VisemeDefinition:
    viseme_id: str
    semantic: str
    articulatory_intent: str
    indicative_phonetic_class: str

    def payload(self) -> dict[str, str]:
        return {
            "visemeId": self.viseme_id,
            "libraryVersion": VISEME_LIBRARY_VERSION,
            "semantic": self.semantic,
            "articulatoryIntent": self.articulatory_intent,
            "indicativePhoneticClass": self.indicative_phonetic_class,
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

    def as_record(self) -> dict[str, str]:
        return {**self.payload(), "definitionHash": self.definition_hash}


_definitions = {
    "REST": VisemeDefinition(
        "REST",
        "Explicit neutral speech pose.",
        "Return only the mapped speech controls to the character's declared neutral mouth pose.",
        "silence or rest; not inferred from absent cues",
    ),
    "A": VisemeDefinition(
        "A",
        "Open central vowel class.",
        "Use the character-specific open-vowel mouth pose.",
        "indicative /a/ class; not a grapheme recognizer",
    ),
    "I": VisemeDefinition(
        "I",
        "Close front unrounded vowel class.",
        "Use the character-specific narrow/front vowel mouth pose.",
        "indicative /i/ class",
    ),
    "U": VisemeDefinition(
        "U",
        "Close rounded back vowel class.",
        "Use the character-specific rounded vowel mouth pose.",
        "indicative /u/ class",
    ),
    "E": VisemeDefinition(
        "E",
        "Mid-front vowel class distinct from schwa.",
        "Use a character-specific mid-front vowel pose.",
        "language-dependent /e/ or /ɛ/ class",
    ),
    "E_PEPET": VisemeDefinition(
        "E_PEPET",
        "Indonesian e-pepet or schwa-like vowel class.",
        "Keep this semantic class separate from E; exact mapping is character/language dependent.",
        "indicative Indonesian schwa class; not text-to-phoneme conversion",
    ),
    "O": VisemeDefinition(
        "O",
        "Mid-back rounded vowel class.",
        "Use a character-specific rounded mid-vowel pose.",
        "language-dependent /o/ or /ɔ/ class",
    ),
    "MBP": VisemeDefinition(
        "MBP",
        "Bilabial closure class.",
        "Use only controls declared by the character profile for lip closure.",
        "indicative /m/, /b/, /p/ class",
    ),
    "FV": VisemeDefinition(
        "FV",
        "Labiodental class.",
        "Use an explicit character mapping; teeth/lip controls are optional.",
        "indicative /f/, /v/ class",
    ),
    "SZ": VisemeDefinition(
        "SZ",
        "Sibilant class.",
        "Use an explicit character mapping; do not assume visible teeth controls.",
        "indicative /s/, /z/ class",
    ),
    "TDLN": VisemeDefinition(
        "TDLN",
        "Broad alveolar consonant class.",
        "Use an explicit approximation when the profile maps this broad class.",
        "indicative /t/, /d/, /l/, /n/ class",
    ),
}

VISEME_LIBRARY: Mapping[str, VisemeDefinition] = MappingProxyType(_definitions)


def get_viseme_definition(viseme_id: str) -> VisemeDefinition:
    try:
        return VISEME_LIBRARY[viseme_id]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Unknown viseme ID: {viseme_id!r}") from exc


def viseme_definition_hash(viseme_id: str) -> str:
    return get_viseme_definition(viseme_id).definition_hash


def list_viseme_definitions() -> tuple[dict[str, str], ...]:
    return tuple(
        VISEME_LIBRARY[viseme_id].as_record()
        for viseme_id in VISEME_IDS
    )
