# R2 — Motion Authority & Character Engine Reconciliation

Date: 2026-12-21. Baseline: R1 reconciliation candidate, with owner-reported Windows PowerShell 5.1 run (18/18 tests, 0 errors, 11 warnings).

## Scope and decision

R2 proposes the existing Universal Motion v1.1.0 as the cross-domain semantic reference (when adopted in the production project), and the v1.2 humanoid document as a conditional procedural articulation profile. The original universal contract and R1 v1.2 text are preserved byte-for-byte. The legacy Build Character path becomes a navigation-only pointer to MOTION_AUTHORITY.md; neither the location of the universal file nor the profile path constitutes a blanket adoption decision.

The universal contract is body-plan aware, requires explicit root policy and one world-translation owner, declares supported/unsupported/not-applicable actions, and separates engine, character and scene validation. The v1.2 document explicitly prescribes a humanoid pelvis hub, fixed measurements and specific action timing. Its scope is narrower. Directly applying its root-origin reset to scene-owned placement, using its constants on arbitrary geometry, and assuming a fixed crouch offset proves floor contact would conflict with universal requirements. Its sample jump is sinusoidal, not a parabola; it cannot establish phase continuity, deterministic reset or ground contact without actual implementation evidence.

## Changes

- Build Character legacy entry now routes to a shared authority map and conditional profile; master prompt and migration note point to the current route.
- v1.2 source preserved without rewriting the historical technical content.
- Validator recognizes a narrow navigation-only pointer with an existing non-pointer target, and still reports real drift. Four regression tests cover valid pointer, missing target, extra rules, and chained pointer.
- README and tooling instructions reflect R2; R1 governance history remains unchanged.
- No new motion engine or executable adapter, new adoption, runtime refactor, or changes to TSA/VIDSOFT/TSAVSkill.

## Results

| Gate | Result |
| --- | --- |
| Tool tests | 22/22 PASS in Linux Python |
| Repository static validation | 0 errors, 9 warnings; exit 0 |
| Strict check | exit 1 (remaining warnings) |
| Profile and universal source preservation | PASS, byte comparison |
| Windows R2 validation | NOT_TESTED by this audit |
| Motion / visual / runtime / external integration | NOT_TESTED |

R2 candidate resolves navigation/semantic scope at documentation level; current project adoption of the humanoid profile and compatibility with actual rigs remain to be verified. Nine remaining warnings belong to R3: Math-film duplicate + version drift, reusable NB version drift, historical references and external provenance. Historical records need not be fabricated or removed to reach release readiness; strict-warning policy requires a documented governance decision.
