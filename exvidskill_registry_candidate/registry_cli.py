from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from exvidskill_registry import CapabilityResolver, CharacterRegistry, RegistryError


def _json_object(value: str) -> dict:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(f"invalid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise argparse.ArgumentTypeError("must be a JSON object")
    return parsed


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Project-local EXVIDSkill character registry candidate")
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)

    register = commands.add_parser("register", help="Register an existing canonical asset")
    register.add_argument("asset")
    register.add_argument("--body-plan", required=True)
    register.add_argument("--revision", default="1")
    register.add_argument("--character-id")
    register.add_argument("--provenance-source", required=True)
    register.add_argument("--owner")
    register.add_argument("--rig-ref")
    register.add_argument("--capability-ref")

    revision = commands.add_parser("register-revision", help="Append an approved asset revision")
    revision.add_argument("character_id")
    revision.add_argument("asset")
    revision.add_argument("--body-plan", required=True)
    revision.add_argument("--revision", required=True)
    revision.add_argument("--approval-ref", required=True)
    revision.add_argument("--provenance-source", required=True)
    revision.add_argument("--owner")
    revision.add_argument("--rig-ref")
    revision.add_argument("--capability-ref")

    commands.add_parser("list", help="List registered character identities")
    for name in ("inspect", "resolve", "reuse"):
        command = commands.add_parser(name)
        command.add_argument("character_id")
        command.add_argument("--revision")
    detect = commands.add_parser("detect", help="Detect missing or changed sources")
    detect.add_argument("character_id", nargs="?")

    resolve = commands.add_parser(
        "resolve-capability",
        help="Resolve a declared action against a character rig and adapter",
    )
    resolve.add_argument("character_id")
    resolve.add_argument("action_id")
    resolve.add_argument("--revision")
    resolve.add_argument("--adapter-id", required=True)
    resolve.add_argument("--adapter-version", required=True)
    resolve.add_argument("--parameters", type=_json_object, default={})
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        registry = CharacterRegistry(args.project_root)
        if args.command == "register":
            result = registry.register_asset(
                args.asset,
                body_plan=args.body_plan,
                asset_revision=args.revision,
                character_id=args.character_id,
                provenance={"source": args.provenance_source, **({"owner": args.owner} if args.owner else {})},
                rig_ref=args.rig_ref,
                capability_ref=args.capability_ref,
            )
        elif args.command == "register-revision":
            result = registry.register_approved_revision(
                args.character_id,
                args.asset,
                body_plan=args.body_plan,
                asset_revision=args.revision,
                approval_ref=args.approval_ref,
                provenance={"source": args.provenance_source, **({"owner": args.owner} if args.owner else {})},
                rig_ref=args.rig_ref,
                capability_ref=args.capability_ref,
            )
        elif args.command == "list":
            result = registry.list_characters()
        elif args.command == "inspect":
            result = registry.inspect(args.character_id)
        elif args.command == "resolve":
            result = registry.resolve(args.character_id, args.revision)
        elif args.command == "reuse":
            result = registry.reuse(args.character_id, args.revision)
        elif args.command == "detect":
            result = registry.detect(args.character_id)
        else:
            result = CapabilityResolver(registry).resolve(
                args.character_id,
                args.action_id,
                adapter_id=args.adapter_id,
                adapter_version=args.adapter_version,
                parameters=args.parameters,
                revision=args.revision,
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.command == "resolve-capability":
            return 0 if result["reusable"] else 3
        return 0
    except (OSError, RegistryError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
