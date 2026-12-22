# TSA — EXVID-PEO-05: Adapter & Motion Reuse

## Status

**Headless reference motion: PASS.** External runtime interoperability, visual animation, and production conformance: **NOT_TESTED**. This is a bounded executable development candidate; it is not a universal animation engine.

## Implementation

- Added `CharacterAdapterInterface` and `ReferenceLocalTransformAdapter` with `bind`, caller-time `evaluate`, `reset`, and context `release`.
- Added an immutable, versioned `walk` action definition (`cyclic_propulsion_v1`) with a one-second loop, bounded `rate` and `amplitude`, semantic left/right propulsion controls, and exact adapter-version requirements.
- Rig profile records now optionally bind `rigSourceRef` and `rigSourceSha256`. Existing profile records without these fields remain readable. The adapter requires and verifies them for executable binding.
- Added three original synthetic executable rig fixtures: two humanoid rigs with distinct hierarchies/control mappings and a wheeled non-humanoid rig.
- The reference evaluator supports only `IN_PLACE`. It applies action-local joint rotations from explicit time/parameters and computes hierarchical matrices. World placement, trajectory, scene clock, camera, environment, and rendering remain external.
- Evaluation starts from an immutable baseline rig snapshot each time. It does not write asset, rig, action-definition, or registry source files.

## Numeric evidence

For `walk`, `time=0.25s`, `rate=1.0`, `amplitude=0.35`:

- Humanoid Alpha local `rotation.x`: left leg **+0.35 rad**, right leg **-0.35 rad**.
- Humanoid Beta maps the same action definition to different controls; left leg evaluates to **+0.2975 rad** using its declared gain.
- Wheeled cart maps the same semantic action to wheel controls; front and rear wheel local `rotation.x` each evaluate to **+0.35 rad**, with no humanoid joints.
- Alpha’s left-foot hierarchy position changes from `[-0.2, 0.1, 0.05]` at `t=0` to approximately `[-0.2, 0.1162001, -0.1416252]` at `t=0.25`. These are synthetic rig coordinates relative to the rig root, not scene/world placement.

## Validation

- Candidate registry, capability, and adapter tests: **38/38 passed** with `python -B -m unittest discover -s development/exvidskill_registry_candidate/tests -p 'test_*.py' -v`.
- Existing tooling regression suite: **37/37 passed** with `python -B -m unittest discover -s tsa_tools/tests -v`.
- CLI and API coverage includes binding/rejection, actual joint and hierarchy changes, deterministic same-time evaluation, seek/repeat/reset, shared action reuse on distinct humanoid rigs, non-humanoid evaluation, source immutability, and rejection of both unsupported root-motion policies.

All rigs/assets used for this proof are synthetic fixtures. `VERIFIED` external evidence, if present in registry records, is not created by this motion test.

## Limitations and status boundaries

- **Headless reference motion:** PASS for the tested synthetic hierarchy and `walk` action only.
- **External runtime interoperability:** NOT_TESTED.
- **Visual animation/readability:** NOT_TESTED.
- **Production/character conformance:** NOT_TESTED.
- No geometry, rigging, renderer, global clock, root trajectory, scene orchestration, or action sequencing.
- Euler local rotations and simple cyclic propulsion are a reference proof, not general locomotion or a pose solver.

## Changed files

- `development/exvidskill_registry_candidate/exvidskill_registry/adapter.py` — interface and reference adapter.
- `development/exvidskill_registry_candidate/exvidskill_registry/action_definitions.py` — versioned action definition and store.
- `development/exvidskill_registry_candidate/exvidskill_registry/profiles.py` — optional rig-source binding.
- `development/exvidskill_registry_candidate/exvidskill_registry/resolver.py` — rig-source staleness check.
- `development/exvidskill_registry_candidate/exvidskill_registry/__init__.py` — public API exports.
- `development/exvidskill_registry_candidate/fixtures/rigs/humanoid_alpha.json`
- `development/exvidskill_registry_candidate/fixtures/rigs/humanoid_beta.json`
- `development/exvidskill_registry_candidate/fixtures/rigs/wheeled_cart.json`
- `development/exvidskill_registry_candidate/tests/test_motion_adapter.py`
- `TSA_EXVID_PEO05_MOTION_REPORT.md`

PEO-03/04 registry and resolver APIs remain available. Canonical skills/contracts, TSAVSkill, and VIDSOFT were not modified. No commit or push was performed.
