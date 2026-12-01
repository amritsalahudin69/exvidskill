from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    path: str
    message: str


@dataclass(frozen=True)
class ContractDocument:
    path: Path
    text: str
    sha256: str


def discover_markdown(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(
        (p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".md"),
        key=lambda p: p.as_posix(),
    )


def load_documents(root: Path) -> list[ContractDocument]:
    documents = []
    for path in discover_markdown(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            text = ""
        documents.append(ContractDocument(path, text, hashlib.sha256(path.read_bytes()).hexdigest()))
    return documents


def relative_path(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def extract_labeled(text: str, label: str) -> str | None:
    pattern = re.compile(
        rf"(?im)^[ \t]*(?:\*\*|#+[ \t]*)?{re.escape(label)}(?:\*\*)?[ \t]*:"
        r"[ \t]*(.+?)[ \t]*(?:\*\*)?[ \t]*$"
    )
    match = pattern.search(text)
    return match.group(1).strip().strip("`*_") if match else None


def extract_status(text: str) -> str | None:
    return extract_labeled(text, "Status")


def extract_version(text: str) -> str | None:
    for label in ("Version", "Draft revision", "Contract version"):
        value = extract_labeled(text, label)
        if value:
            match = re.search(r"\b\d+\.\d+(?:\.\d+(?:-[A-Za-z0-9.-]+)?)?", value)
            if match:
                return match.group(0)
    return None


def filename_version(path: Path) -> str | None:
    match = re.search(r"[_v-](v?\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?)(?=[_. -]|$)", path.stem, re.I)
    if match:
        return match.group(1).lstrip("vV")
    match = re.search(r"[_v-](v?\d+\.\d+(?:-[A-Za-z0-9.-]+)?)(?=[_. -]|$)", path.stem, re.I)
    return match.group(1).lstrip("vV") if match else None


def is_contract_candidate(document: ContractDocument) -> bool:
    name = document.path.name.upper()
    text = document.text.upper()
    exempt = (
        "README",
        "AUDIT",
        "REVIEW",
        "RECONCILIATION",
        "MATRIX",
        "MASTER PROMPT",
    )
    if any(marker in name for marker in exempt):
        return False
    return "CONTRACT" in name or "**CONTRACT ID:**" in text or "CONTRACT ID:" in text


def format_findings(findings: Iterable[Finding]) -> str:
    ordered = sorted(findings, key=lambda f: (f.path, f.severity, f.code, f.message))
    if not ordered:
        return "PASS: no findings"
    lines = []
    for finding in ordered:
        lines.append(
            f"[{finding.severity}] {finding.code} {finding.path}: {finding.message}"
        )
    return "\n".join(lines)
