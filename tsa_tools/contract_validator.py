from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tsa_tools.common import (
    Finding,
    discover_markdown,
    extract_status,
    extract_version,
    filename_version,
    format_findings,
    is_contract_candidate,
    load_documents,
    relative_path,
)


def validate(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    production_roots = [root / "buildcharacter", root / "execution"]
    existing_roots = [p for p in production_roots if p.exists()]
    documents = []
    for production_root in (existing_roots or [root]):
        documents.extend(load_documents(production_root))
    for doc in documents:
        rel = relative_path(root, doc.path)
        if not doc.text.strip():
            findings.append(Finding("EMPTY_DOCUMENT", "ERROR", rel, "Markdown file is empty or unreadable"))
            continue

        if is_contract_candidate(doc):
            version = extract_version(doc.text)
            status = extract_status(doc.text)
            if not version:
                findings.append(Finding("MISSING_METADATA", "ERROR", rel, "Missing a recognizable Version header"))
            if not status:
                findings.append(Finding("MISSING_METADATA", "ERROR", rel, "Missing a recognizable Status header"))

            file_version = filename_version(doc.path)
            if file_version and version and file_version != version:
                findings.append(
                    Finding(
                        "VERSION_MISMATCH",
                        "WARNING",
                        rel,
                        f"Filename version {file_version} differs from header version {version}",
                    )
                )

    all_paths = {doc.path.resolve(): doc.path for doc in documents}
    for doc in documents:
        rel = relative_path(root, doc.path)
        lines = doc.text.splitlines()
        for line in lines:
            line_lower = line.lower()
            if not any(
                marker in line_lower
                for marker in (
                    "companion",
                    "sibling",
                    "parent",
                    "replace",
                    "supersede",
                    "points to",
                    "package contents",
                    "primary source",
                )
            ):
                continue
            if re.match(r"^\s*(?:[#>*+-]|\d+[.)])", line):
                candidates = re.findall(r"`([^`\n]+\.md(?:#[^`\n]*)?)`|!\[[^\]]*\]\(([^)\n]+\.md(?:#[^)\n]*)?)\)|\[[^\]]+\]\(([^)\n]+\.md(?:#[^)\n]*)?)\)", line)
            else:
                candidates = re.findall(r"`([^`\n]+\.md(?:#[^`\n]*)?)`|!\[[^\]]*\]\(([^)\n]+\.md(?:#[^)\n]*)?)\)|\[[^\]]+\]\(([^)\n]+\.md(?:#[^)\n]*)?)\)", line)
            for groups in candidates:
                reference = next((item for item in groups if item), "")
                if "#" in reference:
                    reference = reference.split("#", 1)[0]
                if not reference or "{" in reference or "*" in reference:
                    continue
                clean = reference.replace("\\", "/").strip("<>")
                target = (doc.path.parent / clean).resolve()
                if not target.exists():
                    target_by_name = [p for resolved, p in all_paths.items() if p.name == Path(clean).name]
                    if "/" not in clean and len(target_by_name) == 1:
                        continue
                    # A missing historical predecessor is not an active dependency.
                    # Keep it visible as a warning, not as a passing reference.
                    label = line.lstrip().lower()
                    if label.startswith("**supersedes:**"):
                        code, severity = "HISTORICAL_REFERENCE", "WARNING"
                    elif label.startswith("**historical primary source (external; not bundled):**"):
                        code, severity = "EXTERNAL_PROVENANCE", "WARNING"
                    elif (
                        doc.path.name == "TSA_R0_GOVERNANCE_RECONCILIATION.md"
                        and clean == "TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md"
                        and line.startswith("| R0-05 |")
                        and "points to obsolete" in line
                        and "after confirming" in line
                    ):
                        # Exact known historical recommendation; do not exempt other
                        # report references or turn historical evidence into authority.
                        code, severity = "HISTORICAL_REFERENCE", "WARNING"
                    else:
                        code, severity = "BROKEN_REFERENCE", "ERROR"
                    findings.append(Finding(code, severity, rel, f"Reference target is missing: {clean}"))

    # A compatibility pointer is navigation only, not a second specification.
    # Require an exact document shape and a real, non-pointer Markdown target.
    # Never allow a marker embedded in an active contract to waive drift.
    valid_pointers: set[Path] = set()
    pointer_pattern = re.compile(
        r"# [^\n]+\n\n"
        r"\*\*Version:\*\* [0-9]+(?:\.[0-9]+)+\n"
        r"\*\*Status:\*\* COMPATIBILITY POINTER — not a (?:motion|contract) specification\n"
        r"\*\*Document role:\*\* COMPATIBILITY_POINTER\n"
        r"\*\*Routing target:\*\* `([^`\n]+\.md)`",
    )
    docs_by_path = {d.path.resolve(): d for d in documents}
    for doc in documents:
        if "**Document role:** COMPATIBILITY_POINTER" not in doc.text:
            continue
        match = pointer_pattern.fullmatch(doc.text.strip())
        target = (doc.path.parent / match.group(1)).resolve() if match else None
        target_doc = docs_by_path.get(target)
        if (target_doc is not None and target != doc.path.resolve()
                and target_doc.text.strip()
                and "**Document role:** COMPATIBILITY_POINTER" not in target_doc.text):
            valid_pointers.add(doc.path)
        else:
            findings.append(Finding("INVALID_COMPATIBILITY_POINTER", "ERROR",
                relative_path(root, doc.path), "Expected navigation-only document with an existing non-pointer Markdown target in a production root"))

    # Same filename in both production domains is not evidence of identical
    # semantics. Report divergent bytes independently of exact duplicates.
    by_name: dict[str, list] = {}
    for doc in documents:
        if is_contract_candidate(doc) and doc.path not in valid_pointers:
            by_name.setdefault(doc.path.name, []).append(doc)
    for name, group in sorted(by_name.items()):
        roots = {d.path.relative_to(root).parts[0] for d in group}
        if {"buildcharacter", "execution"} <= roots and len({d.sha256 for d in group}) > 1:
            paths = ", ".join(relative_path(root, d.path) for d in group)
            findings.append(Finding("CROSS_DOMAIN_VERSION_DRIFT", "WARNING", paths,
                f"{name}: same filename, different bytes; canonical authority must be resolved"))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate TSA contract metadata, versions, and internal references")
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    root = args.root.resolve()
    findings = validate(root)
    if args.format == "json":
        import json
        print(json.dumps([vars(f) for f in findings], ensure_ascii=False, indent=2))
    else:
        print(format_findings(findings))
        print(f"SUMMARY: {len(findings)} finding(s)")
    severe = sum(f.severity == "ERROR" for f in findings)
    return 1 if severe else 0


if __name__ == "__main__":
    sys.exit(main())
