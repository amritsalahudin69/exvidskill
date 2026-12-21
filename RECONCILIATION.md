# EXVIDSkill — repository reconciliation candidate

**Date:** 2026-12-21  
**Status:** Static validation PASS with warnings; strict validation FAIL; governance decisions pending.  
**Scope:** Metadata, source navigation, evidence classification, validator regression tests, README. No runtime implementation, adoption promotion, contract rename, or canonical ownership selection.

## Resolved

- Six stale gameplay companion paths in UI and audio documents now point to the existing gameplayexecution directory.
- Audio revision is exposed as Version; HTML runtime version is transcribed from its heading; Build Character motion revision is transcribed from the original status (1.2), not invented.
- Native conversion and draft GLB references now identify the current packaged candidates. The draft's original compatibility baseline remains explicitly recorded. Approval and interoperability are not assumed.
- Supersedes references, specifically declared external historical evidence, and one exact historical R0-05 reference are reported as warnings, not claimed to exist. Active missing companions remain errors.
- Contract CLI exits nonzero for errors, consistent with its documented behavior. Strict integrated checks still fail on warnings. Added tests for both new reference classifications, the narrow R0 exception, warning-only CLI, and same-name cross-domain drift.
- The migration guide and master prompt now flag unresolved character-motion authority. Historical R0 report preserved byte-identically.

## Governance decisions still required

| Concern | Observed evidence | Required decision |
| --- | --- | --- |
| **Motion authority** | Build Character path 03_CHARACTER_MOTION_CONTRACT_v1.1.0.md originally declares v1.2 in its status; Execution path with same filename declares v1.1.0. Different content and original SHA-256: 5708643d5ecbb259c6d18d73c1ae33f7a20b547e7ded773bb1ba6883eac0cf46 vs e3b603e9bab7cd08273d9f463650bc1638237cd68cf9afb4ab1ae396bc43bf77. | Determine whether revised articulation is an adopted amendment or project-specific specialization. Do not automatically replace the universal motion contract. |
| Math-film evidence duplicates | Identical bytes across both roots, header 1.1.0 / filename 1.0.0. | Choose canonical owner/distribution policy and approved filename migration. |
| Reusable NB contract | Header 3.1.0 / filename 1.0.0. | Confirm revision provenance, scope and adoption. |
| Native conversion / GLB / spatial | Newer packaged contracts located; original companion revisions not bundled; GLB draft was written for earlier compatibility baseline. | Explicitly approve compatible binding and validate it in the intended runtime; no automatic adoption. |
| Historical primary source | EP01 source is not bundled. | Supply approved project inputs; obtain historical evidence only if needed. |

The historical predecessor warnings do not require inventing missing archives. The strict checker still reports all warnings. Do not promote this candidate as governance-clean until required authority decisions and applicable validation are complete.

## Validation

Before: 13/13 tooling tests; integrated exit 1, 17 errors and 4 warnings.
After: 18/18 tooling tests; integrated exit 0, 0 errors and 11 warnings; strict exit 1.
The additional warnings arise from the explicit version and drift findings and the reclassification of five historical/external references. No runtime or agent discovery test has been performed.

The source ZIP is unchanged. Python cache artifacts are excluded from the candidate. The candidate is intended for review in a separate directory; do not overwrite a working production repository without reviewing its diff.
