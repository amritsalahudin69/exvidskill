# TSA EXVID-PEO-09 — Stable Release & Repository Cleanup

## Result

**PASS WITH DOCUMENTED LIMITATIONS — EXVIDSkill v1.0.0 package created and validated.** This is the first canonical release version; repository history had no earlier release tag/version. No commit, merge, or push was made. The worktree retains the expected uncommitted release changes.

## Deliverables

| Artifact | Location | SHA-256 |
|---|---|---|
| Portable release ZIP | `C:\Users\HWI-ADMIN\Downloads\EXVIDSkill_v1.0.0.zip` | `b500be28e5a2c9532a32137d0ae69d6df00c187bdfce00a169388a787b741798` |
| Release checksum file | `C:\Users\HWI-ADMIN\Downloads\EXVIDSkill_v1.0.0.zip.sha256` | Matches ZIP |
| Verified development backup | `C:\Users\HWI-ADMIN\Downloads\EXVIDSkill_PEO09_Development_Backup.zip` | `d6258f88a3af532edf7d0b849cfeffaaa906b8a4b3b3ec6bec8ae5a6968f6863` |
| Backup checksum file | `C:\Users\HWI-ADMIN\Downloads\EXVIDSkill_PEO09_Development_Backup.zip.sha256` | Matches backup ZIP |

The backup was generated and its CRC, entry count, sizes, and SHA-256 manifest were checked before cleanup. It contains 313 files (including the pre-release working tree and PEO-08 recovery workspace/archive). Every file selected for cleanup was confirmed present and hash-matching in that backup. Seventy-five development/research/evidence/cache files were then removed from the release worktree. Original facial baseline HTML files, accepted facial templates, canonical contracts, and R2–R4 evidence were retained.

## Packaging and preservation

- Release manifest: `RELEASE_MANIFEST.json`; all 116 payload entries have recorded sizes and SHA-256 hashes. ZIP CRC, extraction, inventory, and POSIX member paths passed.
- PEO-08 baseline archive hash matched the required `ef47a5ef9bb367fab62928b3ffa4afc86b652015145375fd4fa86021f000fba3`.
- Of the 74 accepted PEO-08 manifest sources, 68 are byte-identical. Six documented deltas retain the two canonical repository skill files instead of the PEO-08 candidate-specific appended copies, update stable-package README/core instructions, and correct the selective-validation package test targets. The canonical skill sources were restored from the verified backup and were not modified.
- Windows and WSL (Ubuntu 24.04, Python 3.12.3) extracted/installed the final package; installer verification passed for both skills, Python core and facial references. WSL used Python's ZIP extractor, which preserved the Unicode contract filename.
- Git has no `.gitattributes` file; tracked sources report LF in the index, with existing Windows worktree line-ending variation. The release archive was validated from its exact packaged bytes in Windows and WSL.

## Actual validation evidence

| Check | Result |
|---|---|
| Core candidate regression suite | **PASS — 82/82**, on Windows and WSL |
| TSA tooling regression suite | **PASS — 39/39**, on Windows and WSL |
| Execution proof | **PASS** — baseline-14 identity registered/reused; synthetic core separately resolved `walk` as `RESOLVED_DECLARATION`; caller-local times `0.25s`; leg rotations `+0.35` and `+0.20 rad`; seek/reset deterministic; separate instances; changed sequence evidence becomes `STALE` and plan `BLOCKED` |
| Copilot CLI native discovery | **PASS** — final extracted workspace inventory reports `buildcharacter` and `execution`, `source: project`, under `C:\Users\HWI-ADMIN\AppData\Local\Temp\EXVIDSkill_v1.0.0_verify\.github\skills\`. The host also reported two malformed unrelated user-level skill files; neither selected EXVIDSkill source resolved to those paths, and no global skills were modified. |
| Contract structure | **PASS with 5 retained historical/external warnings; 0 errors** |
| Provenance baseline | **PASS** as a review-candidate ledger only; not a strict governance pass or waiver |
| Scene/production rendering | **NOT_RUN** |

The demo and reference core remain separate. Python outputs have not been bound to the baseline-14 Three.js character.

## Changed scope

Added or updated release files: `.gitignore`; `README.md`; `CHANGELOG.md`; `MIGRATION.md`; `KNOWN_LIMITATIONS.md`; `RECONCILIATION.md`; `RELEASE_MANIFEST.json`; `governance/RELEASE_STATE.md`; `governance/PEO08_CANDIDATE_PACKAGE_MANIFEST.json`; `tsa_tools/README.md`; `tsa_tools/install_skills.py`; `tsa_tools/tests/test_install_skills.py`; `exvidskill_registry_candidate/` (26 packaged files); and this report. Old PEO research reports, the superseded development candidate, duplicate evidence and caches were removed from the worktree only after external verification. Their recoverable contents remain in the Downloads backup. Canonical contract bodies, installed skill sources, original facial baseline HTML, TSAVSkill and VIDSOFT were not modified.

## Limitations and remaining status

- Native runtime interoperability between Python core outputs and the Three.js facial/character reference: **NOT_TESTED**.
- The reference motion adapter supports only synthetic `walk` with `IN_PLACE` root motion. Capability resolution remains declaration-level, not runtime-verified.
- Audio alignment, actual lip-sync, speech intelligibility, and production visual acceptance: **NOT_TESTED**.
- Scene-production/VIDSOFT interoperability and production rendering: **NOT_TESTED**.
- Five provenance warnings remain visible. Proposed event/time/lifecycle, gameplay and presentation contracts remain **PROPOSED / NOT ADOPTED**; humanoid articulation v1.2 is conditional; GLB export remains draft guidance.
- Resource/token savings: **NOT_MEASURED**. No license declaration was supplied.

The release is packaged and validated within the accepted PEO-08 scope. No further production testing or promotion of unverified capabilities is claimed.
