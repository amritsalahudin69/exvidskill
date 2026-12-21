"""Check an exact, reviewable baseline of non-active provenance warnings.

This is not strict validation, user approval, or runtime certification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tsa_tools.validate_tsa import validate

ALLOWED = {"HISTORICAL_REFERENCE", "EXTERNAL_PROVENANCE"}


def key(finding: dict) -> tuple[str, str, str, str]:
    return tuple(finding[k] for k in ("code", "severity", "path", "message"))


def normalized_digest(path: Path) -> str:
    # Newline normalization only: portable across Git LF/CRLF checkouts.
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def check(root: Path) -> list[str]:
    root = root.resolve()
    try:
        ledger = json.loads((root / "governance/provenance_baseline.json").read_text(encoding="utf-8"))
        if ledger["schema"] != 1 or ledger["status"] != "REVIEW_CANDIDATE":
            return ["Invalid ledger schema/status"]
        entries = ledger["entries"]
        expected = Counter(key(e["finding"]) for e in entries)
        problems = []
        if any(n != 1 for n in expected.values()):
            problems.append("Duplicate ledger entry")
        for entry in entries:
            f = entry["finding"]
            if f["severity"] != "WARNING" or f["code"] not in ALLOWED:
                problems.append(f"Not eligible for provenance baseline: {f}")
            if not entry["reason"].strip():
                problems.append(f"Missing review reason: {f}")
            source = (root / f["path"]).resolve()
            if root not in source.parents or not source.is_file():
                problems.append(f"Invalid source path: {f['path']}")
            elif normalized_digest(source) != entry["source_normalized_sha256"]:
                problems.append(f"Source changed: {f['path']}")
        actual = Counter(key(vars(f)) for f in validate(root))
        for finding, count in (actual - expected).items():
            problems.append(f"Unreviewed finding ({count}): {finding}")
        for finding, count in (expected - actual).items():
            problems.append(f"Stale ledger entry ({count}): {finding}")
        return problems
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return [f"Invalid provenance ledger: {exc}"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=REPOSITORY_ROOT)
    args = parser.parse_args()
    problems = check(args.root)
    for problem in problems:
        print("ERROR:", problem)
    print("PROVENANCE_BASELINE:", "FAIL" if problems else "PASS (review candidate; not strict PASS or release authorization)")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
