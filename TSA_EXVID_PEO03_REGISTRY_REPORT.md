# TSA — EXVID-PEO-03: Persistent Character Registry

## Status

**Registry candidate: PASS.** Character animation and runtime conformance: **NOT_TESTED**. This is a development candidate only; it is not part of either canonical skill package and adopts no proposed contract.

## Baseline and scope

- Repository root: `exvidskill`.
- Baseline commit: `67ce95fdd970266af835f5263b817b16b507b760`.
- Existing working-tree reports `TSA_PEO_EXVID_REPORT.md` and `TSA_EXVID_PEO02_ARCHITECTURE_PROPOSAL.md` were preserved.
- Implemented only the approved registry, identity, persistence, and reuse scope. No canonical skill, contract, installer, validator, TSAVSkill, or VIDSOFT source was changed.
- Universal Motion v1.1.0 and the conditional Humanoid Articulation Profile v1.2 remain unchanged. No humanoid anatomy or runtime dependency is imposed.

## Candidate implementation

`development/exvidskill_registry_candidate/` contains a Python standard-library API and CLI. Registry data persists at `<project>/.exvidskill/character-registry.json` in the `EXVIDSkill` namespace.

Each character record has a stable ID, schema version, append-only asset revision history, normalized project-relative source reference, SHA-256 source hash, body plan, provenance, and optional project-relative rig and capability references. Capability references are declarations only; their presence does not establish conformance.

The API supports `register_asset`, `register_approved_revision`, `inspect`, `list_characters`, `resolve`, `reuse`, and `detect`. The CLI exposes matching commands. Re-registering an identical record is idempotent; changed content requires an explicit approved revision with an approval reference. Revisions may point to the same source path with a new hash while preserving the prior revision record. Duplicate source ownership across identities and invalid records are rejected. Source status distinguishes `CURRENT`, `CHANGED`, `MISSING`, `UNSAFE_REFERENCE`, and `UNREADABLE`.

Writes use a project-local exclusive lock and atomic JSON replacement. Source references must resolve inside the project root; no character asset is generated or modified.

## Validation evidence

- Targeted registry tests: **10/10 passed** using `python -B -m unittest discover -s development/exvidskill_registry_candidate/tests -p 'test_*.py' -v`.
- Existing tooling regression suite: **37/37 passed** using `python -B -m unittest discover -s tsa_tools/tests -v`.
- Python compilation check passed for the API, CLI, and tests.
- CLI entry point responds to `--help`; the persistence test also invokes the CLI in a separate process and confirms the registered record is readable.
- Synthetic fixtures only. Tests cover cross-process persistence, idempotence, reuse without source mutation, revision history including same-path changed assets, changed/missing detection, identity/source conflicts, invalid data, and refusal of silent overwrite.

These results validate registry behavior only. They do not validate any character asset, rig, capability, spatial behavior, animation, adapter, or external runtime.

## Limitations

- No automatic geometry creation, rigging, animation, motion engine, sequencing, scene/runtime, renderer, camera, or clock.
- Registry references and hashes establish identity/change detection, not asset quality or capability evidence.
- Registry storage is project-local JSON; shared/network concurrency, crash recovery beyond atomic replacement, and schema migration are not proven.
- No real character asset or external engine was required or tested.

## Changed files

- `development/exvidskill_registry_candidate/exvidskill_registry/__init__.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/registry.py`
- `development/exvidskill_registry_candidate/registry_cli.py`
- `development/exvidskill_registry_candidate/tests/test_registry.py`
- `TSA_EXVID_PEO03_REGISTRY_REPORT.md`

No commit or push was performed.
