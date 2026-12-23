"""Small project-local, append-only character identity registry.

This is a development candidate, not part of the canonical skill packages.
It records asset metadata and source hashes; it does not inspect or certify rigs.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
from typing import Any, Iterator
from uuid import uuid4

NAMESPACE = "EXVIDSkill"
REGISTRY_SCHEMA_VERSION = 1
RECORD_SCHEMA_VERSION = 1
REGISTRY_RELATIVE_PATH = Path(".exvidskill") / "character-registry.json"
_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_HASH_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_REVISION_KEYS = {
    "recordSchemaVersion",
    "characterId",
    "assetRevision",
    "canonicalSourceRef",
    "sourceSha256",
    "bodyPlan",
    "provenance",
    "rigRef",
    "capabilityRef",
}
_CHARACTER_KEYS = {"characterId", "createdAt", "revisions"}
_REGISTRY_KEYS = {"namespace", "registrySchemaVersion", "characters"}


class RegistryError(Exception):
    """Invalid registry data or operation."""


class SourceConflict(RegistryError):
    """An identity or source reference conflicts with registered history."""


class RevisionRequired(SourceConflict):
    """A changed source must be registered as an explicitly approved revision."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise RegistryError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _nonempty(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{label} must be a non-empty string")
    return value.strip()


def _validate_id(character_id: Any) -> str:
    value = _nonempty(character_id, "character_id")
    if not _ID_PATTERN.fullmatch(value):
        raise RegistryError("character_id contains unsupported characters")
    return value


def _validate_portable_ref(value: Any, label: str) -> str:
    ref = _nonempty(value, label)
    path = PurePosixPath(ref)
    if (
        "\\" in ref
        or ":" in ref
        or path.is_absolute()
        or path.as_posix() != ref
        or any(part in ("", ".", "..") for part in path.parts)
    ):
        raise RegistryError(f"{label} must be a normalized project-relative path")
    return ref


def _validate_revision_record(value: Any, expected_id: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != _REVISION_KEYS:
        raise RegistryError("Invalid character revision fields")
    if value["recordSchemaVersion"] != RECORD_SCHEMA_VERSION:
        raise RegistryError("Unsupported character record schema version")
    if _validate_id(value["characterId"]) != expected_id:
        raise RegistryError("Revision characterId does not match its registry key")
    _nonempty(value["assetRevision"], "assetRevision")
    _validate_portable_ref(value["canonicalSourceRef"], "canonicalSourceRef")
    if not isinstance(value["sourceSha256"], str) or not _HASH_PATTERN.fullmatch(value["sourceSha256"]):
        raise RegistryError("sourceSha256 must be a lowercase SHA-256 digest")
    _nonempty(value["bodyPlan"], "bodyPlan")
    provenance = value["provenance"]
    if not isinstance(provenance, dict) or not provenance:
        raise RegistryError("provenance must be a non-empty object")
    allowed_provenance = {"source", "owner", "approvalRef"}
    if set(provenance) - allowed_provenance:
        raise RegistryError("Unsupported provenance fields")
    _nonempty(provenance.get("source"), "provenance.source")
    for key in ("owner", "approvalRef"):
        if key in provenance:
            _nonempty(provenance[key], f"provenance.{key}")
    for key in ("rigRef", "capabilityRef"):
        if value[key] is not None:
            _validate_portable_ref(value[key], key)
    return value


class CharacterRegistry:
    """Read/write character records under ``<project>/.exvidskill``."""

    def __init__(self, project_root: str | Path):
        root = Path(project_root).expanduser().resolve()
        if not root.is_dir():
            raise RegistryError(f"Project root does not exist: {root}")
        self.project_root = root
        self.registry_path = root / REGISTRY_RELATIVE_PATH
        self.state_dir = self.registry_path.parent
        self.lock_path = self.registry_path.with_suffix(self.registry_path.suffix + ".lock")

    def register_asset(
        self,
        asset_path: str | Path,
        *,
        body_plan: str,
        provenance: dict[str, str],
        asset_revision: str = "1",
        character_id: str | None = None,
        rig_ref: str | Path | None = None,
        capability_ref: str | Path | None = None,
    ) -> dict[str, Any]:
        """Register an existing asset; exact repeat is idempotent.

        A changed source, reused ID with different metadata, or duplicate source
        path never overwrites history. Use ``register_approved_revision`` instead.
        """
        source_ref, source_path = self._source_reference(asset_path)
        digest = self._hash_file(source_path)
        body_plan = _nonempty(body_plan, "body_plan")
        asset_revision = _nonempty(asset_revision, "asset_revision")
        clean_provenance = self._normalize_provenance(provenance, approved=False)
        desired = self._make_revision(
            character_id if character_id is not None else f"char_{uuid4().hex}",
            asset_revision,
            source_ref,
            digest,
            body_plan,
            clean_provenance,
            rig_ref,
            capability_ref,
        )

        with self._write_lock():
            registry = self._load()
            matching_source = self._characters_for_source(registry, source_ref)
            resolved_id = character_id
            if resolved_id is None and matching_source:
                if len(matching_source) != 1:
                    raise SourceConflict("Source reference is associated with multiple identities")
                resolved_id = matching_source[0]
                desired["characterId"] = resolved_id
            if resolved_id is not None:
                resolved_id = _validate_id(resolved_id)
                desired["characterId"] = resolved_id
            else:
                resolved_id = desired["characterId"]

            existing = registry["characters"].get(resolved_id)
            if existing is not None:
                for record in existing["revisions"]:
                    if record == desired:
                        return self._resolve_record(record)
                if any(r["canonicalSourceRef"] == source_ref for r in existing["revisions"]):
                    raise RevisionRequired(
                        "Source is already registered but its hash or metadata differs; "
                        "register an approved revision explicitly"
                    )
                raise SourceConflict(
                    "character_id already exists; use a new identity or register an approved revision"
                )
            if matching_source and matching_source[0] != resolved_id:
                raise SourceConflict("canonicalSourceRef is already assigned to another characterId")

            registry["characters"][resolved_id] = {
                "characterId": resolved_id,
                "createdAt": self._now(),
                "revisions": [desired],
            }
            self._save(registry)
            return self._resolve_record(desired)

    def register_approved_revision(
        self,
        character_id: str,
        asset_path: str | Path,
        *,
        asset_revision: str,
        body_plan: str,
        provenance: dict[str, str],
        approval_ref: str,
        rig_ref: str | Path | None = None,
        capability_ref: str | Path | None = None,
    ) -> dict[str, Any]:
        """Append a revision only with an explicit approval reference."""
        character_id = _validate_id(character_id)
        asset_revision = _nonempty(asset_revision, "asset_revision")
        approval_ref = _nonempty(approval_ref, "approval_ref")
        source_ref, source_path = self._source_reference(asset_path)
        digest = self._hash_file(source_path)
        desired = self._make_revision(
            character_id,
            asset_revision,
            source_ref,
            digest,
            _nonempty(body_plan, "body_plan"),
            self._normalize_provenance(provenance, approved=True, approval_ref=approval_ref),
            rig_ref,
            capability_ref,
        )

        with self._write_lock():
            registry = self._load()
            character = registry["characters"].get(character_id)
            if character is None:
                raise RegistryError(f"Unknown character_id: {character_id}")
            for record in character["revisions"]:
                if record == desired:
                    return self._resolve_record(record)
                if record["assetRevision"] == asset_revision:
                    raise SourceConflict("assetRevision already exists with different content")
            owner_ids = self._characters_for_source(registry, source_ref)
            if owner_ids and owner_ids != [character_id]:
                raise SourceConflict("canonicalSourceRef is already assigned to another characterId")
            character["revisions"].append(desired)
            self._save(registry)
            return self._resolve_record(desired)

    def list_characters(self) -> list[dict[str, Any]]:
        registry = self._load()
        result = []
        for character_id, character in sorted(registry["characters"].items()):
            latest = character["revisions"][-1]
            resolved = self._resolve_record(latest)
            result.append({
                "characterId": character_id,
                "createdAt": character["createdAt"],
                "latestRevision": latest["assetRevision"],
                "sourceStatus": resolved["sourceStatus"],
                "sourceRef": latest["canonicalSourceRef"],
                "sourceSha256": latest["sourceSha256"],
                "bodyPlan": latest["bodyPlan"],
            })
        return result

    def inspect(self, character_id: str) -> dict[str, Any]:
        character = self._character(character_id)
        return {
            **character,
            "revisions": [self._resolve_record(record) for record in character["revisions"]],
        }

    def resolve(self, character_id: str, revision: str | None = None) -> dict[str, Any]:
        character = self._character(character_id)
        if revision is None:
            record = character["revisions"][-1]
        else:
            revision = _nonempty(revision, "revision")
            record = next(
                (item for item in character["revisions"] if item["assetRevision"] == revision),
                None,
            )
            if record is None:
                raise RegistryError(f"Unknown asset revision: {revision}")
        return self._resolve_record(record)

    def reuse(self, character_id: str, revision: str | None = None) -> dict[str, Any]:
        """Resolve an unchanged source or refuse reuse without modifying it."""
        resolved = self.resolve(character_id, revision)
        if resolved["sourceStatus"] != "CURRENT":
            raise RegistryError(
                f"Cannot reuse {character_id}@{resolved['assetRevision']}: "
                f"source status is {resolved['sourceStatus']}"
            )
        return resolved

    def detect(self, character_id: str | None = None) -> list[dict[str, Any]]:
        registry = self._load()
        if character_id is None:
            characters = registry["characters"].values()
        else:
            characters = [self._character(character_id)]
        findings = []
        for character in characters:
            for record in character["revisions"]:
                resolved = self._resolve_record(record)
                if resolved["sourceStatus"] != "CURRENT":
                    findings.append({
                        "characterId": record["characterId"],
                        "assetRevision": record["assetRevision"],
                        "sourceRef": record["canonicalSourceRef"],
                        "sourceStatus": resolved["sourceStatus"],
                    })
        return findings

    def _character(self, character_id: str) -> dict[str, Any]:
        character_id = _validate_id(character_id)
        character = self._load()["characters"].get(character_id)
        if character is None:
            raise RegistryError(f"Unknown character_id: {character_id}")
        return character

    def _source_reference(self, asset_path: str | Path) -> tuple[str, Path]:
        path = Path(asset_path).expanduser()
        candidate = path if path.is_absolute() else self.project_root / path
        try:
            resolved = candidate.resolve(strict=True)
            relative = resolved.relative_to(self.project_root)
        except (OSError, ValueError) as exc:
            raise RegistryError("Asset must exist inside the project root") from exc
        if not resolved.is_file():
            raise RegistryError("Asset source must be a file")
        return relative.as_posix(), resolved

    def _reference_path(self, ref: str) -> tuple[str, Path]:
        ref = _validate_portable_ref(ref, "reference")
        candidate = self.project_root.joinpath(*PurePosixPath(ref).parts)
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(self.project_root)
        except (OSError, ValueError) as exc:
            raise RegistryError(f"Reference must resolve to an existing project file: {ref}") from exc
        if not resolved.is_file():
            raise RegistryError(f"Reference must be a file: {ref}")
        return resolved.relative_to(self.project_root).as_posix(), resolved

    def _make_revision(
        self,
        character_id: str,
        asset_revision: str,
        source_ref: str,
        source_hash: str,
        body_plan: str,
        provenance: dict[str, str],
        rig_ref: str | Path | None,
        capability_ref: str | Path | None,
    ) -> dict[str, Any]:
        rig = self._reference_path(rig_ref)[0] if rig_ref is not None else None
        capability = self._reference_path(capability_ref)[0] if capability_ref is not None else None
        record = {
            "recordSchemaVersion": RECORD_SCHEMA_VERSION,
            "characterId": _validate_id(character_id),
            "assetRevision": _nonempty(asset_revision, "assetRevision"),
            "canonicalSourceRef": _validate_portable_ref(source_ref, "canonicalSourceRef"),
            "sourceSha256": source_hash,
            "bodyPlan": _nonempty(body_plan, "bodyPlan"),
            "provenance": provenance,
            "rigRef": rig,
            "capabilityRef": capability,
        }
        return _validate_revision_record(record, character_id)

    @staticmethod
    def _normalize_provenance(
        provenance: dict[str, str],
        *,
        approved: bool,
        approval_ref: str | None = None,
    ) -> dict[str, str]:
        if not isinstance(provenance, dict):
            raise RegistryError("provenance must be an object")
        clean: dict[str, str] = {"source": _nonempty(provenance.get("source"), "provenance.source")}
        owner = provenance.get("owner")
        if owner is not None:
            clean["owner"] = _nonempty(owner, "provenance.owner")
        if approved:
            clean["approvalRef"] = _nonempty(approval_ref, "approval_ref")
        elif approval_ref is not None:
            clean["approvalRef"] = _nonempty(approval_ref, "approval_ref")
        extra = set(provenance) - {"source", "owner", "approvalRef"}
        if extra:
            raise RegistryError(f"Unsupported provenance fields: {sorted(extra)}")
        if "approvalRef" in provenance:
            supplied = _nonempty(provenance["approvalRef"], "provenance.approvalRef")
            if approved and supplied != clean["approvalRef"]:
                raise RegistryError("Conflicting approval references")
            clean["approvalRef"] = supplied
        return clean

    @staticmethod
    def _hash_file(path: Path) -> str:
        try:
            before = path.stat()
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            after = path.stat()
        except OSError as exc:
            raise RegistryError(f"Cannot read asset source: {path}") from exc
        if (
            before.st_size != after.st_size
            or before.st_mtime_ns != after.st_mtime_ns
            or before.st_ino != after.st_ino
        ):
            raise RegistryError("Asset changed while its source hash was being computed")
        return digest.hexdigest()

    def _source_status(self, ref: str, expected_hash: str) -> tuple[str, str | None]:
        try:
            clean_ref = _validate_portable_ref(ref, "canonicalSourceRef")
            candidate = self.project_root.joinpath(*PurePosixPath(clean_ref).parts)
            source = candidate.resolve(strict=True)
            source.relative_to(self.project_root)
        except FileNotFoundError:
            return "MISSING", None
        except (OSError, ValueError, RegistryError):
            return "UNSAFE_REFERENCE", None
        if not source.is_file():
            return "MISSING", None
        try:
            actual_hash = self._hash_file(source)
        except RegistryError:
            return "UNREADABLE", str(source)
        if actual_hash != expected_hash:
            return "CHANGED", str(source)
        return "CURRENT", str(source)

    def _resolve_record(self, record: dict[str, Any]) -> dict[str, Any]:
        status, resolved_path = self._source_status(
            record["canonicalSourceRef"], record["sourceSha256"]
        )
        return {**record, "sourceStatus": status, "resolvedPath": resolved_path}

    def _characters_for_source(self, registry: dict[str, Any], source_ref: str) -> list[str]:
        return [
            character_id
            for character_id, character in registry["characters"].items()
            if any(r["canonicalSourceRef"] == source_ref for r in character["revisions"])
        ]

    def _load(self) -> dict[str, Any]:
        if self.state_dir.is_symlink() or self.registry_path.is_symlink():
            raise RegistryError("Registry path must not be a symbolic link")
        if not self.registry_path.exists():
            return self._empty_registry()
        try:
            with self.registry_path.open("r", encoding="utf-8") as stream:
                registry = json.load(stream, object_pairs_hook=_unique_object)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise RegistryError(f"Cannot read registry: {exc}") from exc
        return self._validate_registry(registry)

    def _validate_registry(self, registry: Any) -> dict[str, Any]:
        if not isinstance(registry, dict) or set(registry) != _REGISTRY_KEYS:
            raise RegistryError("Invalid registry fields")
        if registry["namespace"] != NAMESPACE:
            raise RegistryError("Registry namespace is not EXVIDSkill")
        if registry["registrySchemaVersion"] != REGISTRY_SCHEMA_VERSION:
            raise RegistryError("Unsupported registry schema version")
        characters = registry["characters"]
        if not isinstance(characters, dict):
            raise RegistryError("characters must be an object")
        source_owners: dict[str, str] = {}
        for key, character in characters.items():
            character_id = _validate_id(key)
            if not isinstance(character, dict) or set(character) != _CHARACTER_KEYS:
                raise RegistryError(f"Invalid character record: {character_id}")
            if _validate_id(character["characterId"]) != character_id:
                raise RegistryError("Character key does not match characterId")
            _nonempty(character["createdAt"], "createdAt")
            revisions = character["revisions"]
            if not isinstance(revisions, list) or not revisions:
                raise RegistryError(f"Character has no revisions: {character_id}")
            seen_revisions = set()
            for revision in revisions:
                _validate_revision_record(revision, character_id)
                if revision["assetRevision"] in seen_revisions:
                    raise RegistryError(f"Duplicate assetRevision: {character_id}")
                seen_revisions.add(revision["assetRevision"])
                source_ref = revision["canonicalSourceRef"]
                owner = source_owners.setdefault(source_ref, character_id)
                if owner != character_id:
                    raise RegistryError(
                        f"Source reference is assigned to multiple identities: {source_ref}"
                    )
        return registry

    @staticmethod
    def _empty_registry() -> dict[str, Any]:
        return {
            "namespace": NAMESPACE,
            "registrySchemaVersion": REGISTRY_SCHEMA_VERSION,
            "characters": {},
        }

    def _save(self, registry: dict[str, Any]) -> None:
        self._validate_registry(registry)
        if self.state_dir.is_symlink() or self.registry_path.is_symlink():
            raise RegistryError("Registry path must not be a symbolic link")
        self.state_dir.mkdir(parents=True, exist_ok=True)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                newline="\n",
                dir=self.state_dir,
                prefix=".character-registry-",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary_path = Path(stream.name)
                json.dump(registry, stream, ensure_ascii=False, indent=2, sort_keys=True)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_path, self.registry_path)
        except OSError as exc:
            raise RegistryError(f"Cannot persist registry: {exc}") from exc
        finally:
            if temporary_path is not None and temporary_path.exists():
                temporary_path.unlink()

    @contextmanager
    def _write_lock(self) -> Iterator[None]:
        if self.state_dir.is_symlink():
            raise RegistryError("Registry directory must not be a symbolic link")
        self.state_dir.mkdir(parents=True, exist_ok=True)
        try:
            descriptor = os.open(
                self.lock_path,
                os.O_CREAT | os.O_EXCL | os.O_WRONLY,
                0o600,
            )
        except FileExistsError as exc:
            raise RegistryError(f"Registry is locked; inspect {self.lock_path}") from exc
        try:
            with os.fdopen(descriptor, "w", encoding="ascii") as lock:
                lock.write(f"{os.getpid()}\n")
            yield
        finally:
            try:
                self.lock_path.unlink()
            except FileNotFoundError:
                pass

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
