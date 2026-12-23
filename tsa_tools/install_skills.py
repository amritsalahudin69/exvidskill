"""Install/verify EXVIDSkill project-local skills and their reference payload.

Copies canonical sources without mutation. No host discovery or runtime claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
NAMES = ("buildcharacter", "execution")
ROOT_PAYLOADS = ("exvidskill_registry_candidate", "faceexpretion")


class InstallError(RuntimeError):
    pass


def inventory(root: Path) -> dict:
    if not root.is_dir() or root.is_symlink() or root.resolve() != root:
        raise InstallError(f"Invalid or redirected directory: {root}")
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or path.resolve() != path:
            raise InstallError(f"Redirected path: {path}")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def check_sources(source: Path) -> dict:
    source = source.resolve()
    expected = {}
    for name in (*NAMES, *ROOT_PAYLOADS):
        folder = source / name
        expected[name] = inventory(folder)
        if name not in NAMES:
            continue
        if "SKILL.md" not in expected[name]:
            raise InstallError(f"Missing entry point: {folder}")
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        # Deliberately small portable frontmatter profile: two single-line fields.
        match = re.match(r"\A---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n(.+)", text, re.S)
        if not match or match.group(1) != name or not match.group(2).strip() or not match.group(3).strip():
            raise InstallError(f"Invalid entry frontmatter/body: {folder / 'SKILL.md'}")
        for link in re.findall(r"\]\(([^)]+)\)", text):
            target = (folder / unquote(link)).resolve()
            if (not target.is_file()
                    or not any(source / n in target.parents for n in NAMES)):
                raise InstallError(f"Invalid entry link in {name}: {link}")
    return expected


def verify(source: Path, project: Path) -> dict:
    expected = check_sources(source)
    project = project.resolve()
    dest = project / ".github" / "skills"
    if dest.resolve() != dest:
        raise InstallError(f"Redirected destination: {dest}")
    for name in NAMES:
        actual = inventory(dest / name)
        if actual != expected[name]:
            raise InstallError(f"Installed package differs from canonical source: {dest / name}")
    for name in ROOT_PAYLOADS:
        actual = inventory(project / name)
        if actual != expected[name]:
            raise InstallError(f"Installed payload differs from canonical source: {project / name}")
    return {"status": "PASS", "check": "byte_inventory", "native_discovery": "NOT_TESTED",
            "destination": str(dest), "files": expected}


def install(source: Path, project: Path) -> dict:
    source = source.resolve()
    project = project.resolve()
    if not project.is_dir():
        raise InstallError(f"Project root must already exist: {project}")
    expected = check_sources(source)
    dest = project / ".github" / "skills"
    if dest.resolve() != dest:
        raise InstallError(f"Redirected destination: {dest}")
    present_skills = [
        name for name in NAMES
        if (dest / name).exists() or (dest / name).is_symlink()
    ]
    if present_skills:
        if set(present_skills) == set(NAMES):
            return verify(source, project)  # complete installation is idempotent
        raise InstallError(
            f"Partial skill installation/conflict: {present_skills}; "
            "review both skills before installing"
        )
    for name in ROOT_PAYLOADS:
        target = project / name
        if target.exists() or target.is_symlink():
            if inventory(target) != expected[name]:
                raise InstallError(f"Existing payload differs from canonical source: {target}")

    dest.mkdir(parents=True, exist_ok=True)
    created = []
    to_create = list(NAMES)
    to_create.extend(
        name for name in ROOT_PAYLOADS
        if not (project / name).exists() and not (project / name).is_symlink()
    )
    try:
        with tempfile.TemporaryDirectory(prefix=".exvid-stage-", dir=dest) as staged:
            staged = Path(staged)
            for name in to_create:
                shutil.copytree(source / name, staged / name)
                if inventory(staged / name) != expected[name]:
                    raise InstallError(f"Staged copy failed verification: {name}")
            for name in to_create:
                target = dest / name if name in NAMES else project / name
                if target.exists() or target.is_symlink():
                    raise InstallError(f"Concurrent conflict: {target}")
                # Create destination exclusively before copying; no replacement.
                target.mkdir()
                created.append(target)
                shutil.copytree(staged / name, target, dirs_exist_ok=True)
        return verify(source, project)
    except Exception:
        for target in reversed(created):
            # Roll back only folders this invocation created.
            shutil.rmtree(target)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("install", "verify"))
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = (install if args.mode == "install" else verify)(ROOT, args.project_root)
        if args.json:
            print(json.dumps(result, ensure_ascii=True, indent=2))
        else:
            for name, files in result["files"].items():
                print(f"PASS {name}: {len(files)} files; byte-identical")
            print("DESTINATION:", result["destination"])
            print("NATIVE_DISCOVERY: NOT_TESTED (use installed host)")
        return 0
    except (OSError, InstallError, UnicodeError) as exc:
        print("BLOCKED:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
