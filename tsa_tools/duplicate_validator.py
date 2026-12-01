from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tsa_tools.common import Finding, discover_markdown, format_findings, relative_path


def validate(root: Path) -> list[Finding]:
    groups: dict[str, list[Path]] = defaultdict(list)
    production_roots = [root / "buildcharacter", root / "execution"]
    existing_roots = [p for p in production_roots if p.exists()]
    paths = []
    for production_root in (existing_roots or [root]):
        paths.extend(discover_markdown(production_root))
    for path in paths:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        groups[digest].append(path)

    findings = []
    for digest, paths in sorted(groups.items()):
        if len(paths) > 1:
            names = ", ".join(relative_path(root, p) for p in sorted(paths))
            findings.append(
                Finding(
                    "EXACT_DUPLICATE",
                    "WARNING",
                    names,
                    f"SHA-256 {digest}; exact duplicate requires canonical/distribution decision",
                )
            )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect exact byte-identical duplicate Markdown contracts")
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--strict", action="store_true", help="Return 1 when exact duplicates are found")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    root = args.root.resolve()
    findings = validate(root)
    if args.format == "json":
        print(json.dumps([vars(f) for f in findings], ensure_ascii=False, indent=2))
    else:
        print(format_findings(findings))
        print(f"SUMMARY: {len(findings)} duplicate group(s)")
    return 1 if args.strict and findings else 0


if __name__ == "__main__":
    sys.exit(main())
