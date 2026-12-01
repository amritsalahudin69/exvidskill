from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tsa_tools.common import Finding, format_findings, load_documents, relative_path
from tsa_tools.contract_validator import validate as validate_contracts
from tsa_tools.duplicate_validator import validate as validate_duplicates


def validate(root: Path) -> list[Finding]:
    findings = validate_contracts(root)
    findings.extend(validate_duplicates(root))

    for root_name in ("buildcharacter", "execution"):
        production_root = root / root_name
        if not production_root.exists():
            findings.append(Finding("MISSING_PRODUCTION_ROOT", "ERROR", root_name, "Expected production root is missing"))

    # Cross-root duplicate classification is reported; no source mutation or adoption upgrade is performed.
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the integrated TSA repository validator")
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--strict", action="store_true", help="Treat warnings and review findings as failures")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    root = args.root.resolve()
    findings = validate(root)
    if args.format == "json":
        print(json.dumps([vars(f) for f in findings], ensure_ascii=False, indent=2))
    else:
        print(format_findings(findings))
        counts = {}
        for f in findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        print("SUMMARY: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    if findings:
        if args.strict:
            return 1
        if any(f.severity == "ERROR" for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
