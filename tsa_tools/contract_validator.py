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

    by_resolved_name: dict[str, list[Path]] = {}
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
                    findings.append(
                        Finding("BROKEN_REFERENCE", "ERROR", rel, f"Reference target is missing: {clean}")
                    )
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
    severe = sum(f.severity in ("ERROR", "WARNING") for f in findings)
    return 1 if severe else 0


if __name__ == "__main__":
    sys.exit(main())
