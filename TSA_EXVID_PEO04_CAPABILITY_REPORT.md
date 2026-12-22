# TSA — EXVID-PEO-04: Rig & Capability Resolution

## Status

**Rig-profile and capability resolver candidate: PASS.** Runtime animation and real-character conformance: **NOT_TESTED**. This extends the PEO-03 development candidate; it does not create a second registry or adopt a proposed contract.

## Scope and authority

- Baseline repository commit: `67ce95fdd970266af835f5263b817b16b507b760`.
- Persistent character identity remains in the PEO-03 `CharacterRegistry` under `<project>/.exvidskill/character-registry.json`.
- Rig profiles, capability records, and optional evidence are immutable, content-hashed JSON sidecars in the same `.exvidskill` namespace. Character revisions continue to reference them using the existing `rigRef` and `capabilityRef` fields.
- Action IDs and root-motion policies follow Universal Motion v1.1.0. The Humanoid Articulation Profile v1.2 remains conditional; non-humanoid profiles use their own control maps.
- No canonical skill, contract, installer, validator, TSAVSkill, or VIDSOFT source was changed. No proposed contract was adopted.

## Implemented

- **Rig profile:** schema/profile versions, character and asset revision identity, asset SHA-256, body plan, rig mode, named control map, axes, units, origin, optional contact profile, and canonical content hash.
- **Capability record:** version, bound rig-profile hash, adapter ID and exact compatible versions, action declaration, required control names, numeric parameter bounds, root-motion policy, and optional per-action evidence reference.
- **Resolver/API:** `CapabilityResolver.resolve(...)` resolves a registered revision and sidecars, checks hashes and supported versions, checks rig-control declarations, adapter compatibility and requested parameter ranges, and returns the selected capability or a bounded extension recommendation.
- **CLI:** `resolve-capability` accepts the character/action, adapter ID/version, optional revision, and JSON parameters.
- **Evidence routing:** evidence records and referenced artifacts must be parseable, hash-current, and bound to the exact asset revision, rig profile, capability definition, action, and adapter. Missing evidence is `NOT_PROVIDED`; stale or mismatched evidence cannot return `VERIFIED`. Evidence file presence alone is insufficient.

Resolution separates:

1. **Declaration** — `SUPPORTED`, `UNSUPPORTED`, or `NOT_APPLICABLE`.
2. **Structural metadata compatibility** — required controls present in the declared rig-profile control map, plus exact adapter compatibility.
3. **Runtime evidence state** — `NOT_PROVIDED`, `STALE`, `FAILED`, or `VERIFIED`.

`VERIFIED` means the external result record and artifact are current, structured, hash-consistent, and binding-matched; the resolver does not execute or authenticate an external runtime. Synthetic test evidence is not production evidence.

## Validation evidence

- Registry candidate suite (PEO-03 + PEO-04): **28/28 passed** with `python -B -m unittest discover -s development/exvidskill_registry_candidate/tests -p 'test_*.py' -v`.
- Existing tooling regression suite: **37/37 passed** with `python -B -m unittest discover -s tsa_tools/tests -v`.
- CLI help and a subprocess CLI resolution case passed.
- Synthetic fixtures cover procedural humanoid and wheeled non-humanoid profiles, supported and unsupported actions, missing required control, invalid and undeclared parameters, altered rig/capability hashes, asset-revision mismatch, missing and stale evidence, incompatible adapter, resolver version incompatibility, and unchanged asset/profile bytes across action requests.

Tests prove metadata resolution behavior only. They do not inspect actual rig geometry/hierarchies or execute animation.

## Limitations

- Control-map compatibility is against declared profile metadata; the resolver does not parse or inspect a real rig.
- Axes, units, origin, body plan, contact profile, and capability declarations are not independently certified.
- Adapter version matching is exact; no semantic-version range negotiation is implemented.
- Evidence integrity and binding are checked, but external verifier authenticity and runtime execution are outside this candidate.
- No pose evaluation, action sequencing, motion engine, renderer, scene/runtime, rigging, or geometry reconstruction.

## Changed files in this milestone

- `development/exvidskill_registry_candidate/exvidskill_registry/profiles.py` — new immutable profile/evidence record APIs and storage.
- `development/exvidskill_registry_candidate/exvidskill_registry/resolver.py` — new capability resolver.
- `development/exvidskill_registry_candidate/exvidskill_registry/__init__.py` — additive public API exports.
- `development/exvidskill_registry_candidate/registry_cli.py` — additive `resolve-capability` command.
- `development/exvidskill_registry_candidate/tests/test_capability_resolver.py` — synthetic focused tests.
- `TSA_EXVID_PEO04_CAPABILITY_REPORT.md` — this report.

PEO-03 registry implementation and tests were preserved. No commit or push was performed.
