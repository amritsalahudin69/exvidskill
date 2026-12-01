# TSA — Corehandling Cross-Contract Review (static candidate audit)

**Scope:** Three draft documents in `corehandling/` and initial compatibility with the Gameplay Execution draft.
**Evidence status:** Static source inspection only; no browser/runtime validation; **not an adoption decision**.

## Identity

| Contract | SHA-256 | Status |
|---|---|---|
| `01_SHARED_CONTROL_EVENT_CONTRACT.md` | `9c105befc99dcebf` (prefix) | PROPOSED / NOT ADOPTED |
| `02_TIME_SIMULATION_REPLAY_CONTRACT.md` | `8cd9b9937d806b2a` (prefix) | PROPOSED / NOT ADOPTED |
| `03_DOMAIN_LIFECYCLE_HANDSHAKE.md` | `6aab5b9e19210716` (prefix) | PROPOSED / NOT ADOPTED |
| `gameplay/01_GAMEPLAY_EXECUTION_CONTRACT.md` | `374b56927c024204` (prefix) | PROPOSED / NOT ADOPTED |

Hashes are **prefixes for review readability**, not sufficient standalone integrity identifiers. Calculate full hash for formal registry/adoption.

## Scope/ownership review

1. Contract 01 owns command-vs-event semantics, idempotence, single-writer state, ordering.
2. Contract 02 owns clock/time-mode distinctions, fixed-step, replay provenance and seek/cue policy.
3. Contract 03 owns readiness, update handshake, lifecycle/epoch cancellation and resource disposal.
4. Gameplay 01 owns the game execution workflow, playable-loop acceptance and evidence, delegating specialized mechanics and temporal/lifecycle semantics to the responsible contracts.

**Static finding:** No necessary new shared engine is implied. Terms `reset`, `pause`, `scene switch`, and `dispose` appear across contracts because they are cross-cutting, but each document assigns different authority (command; time; lifecycle; production acceptance). This is not evidence of a runtime conflict.

## Risks to resolve at formal adoption

- All documents are candidate drafts; no project must activate them merely by folder inclusion.
- Whether existing runtime callbacks, event IDs, state ownership, clock bridges and teardown semantics satisfy these drafts remains **NOT_TESTED**.
- Existing TSA source files may carry content updates without a version bump. Formal precedence requires actual full-content hashes, semantic comparison and user-approved source identity.
- Distinguish `NOT_APPLICABLE` domain features from `NOT_TESTED` executable features when applying acceptance matrices.
- Film production's absolute seeking must not be imposed on unrecorded live gameplay, and game physics must not take control of the film's approved shot director.
- A truly offline single HTML file cannot rely on a CDN/library fetched from the network at runtime.

## Static-check result

**PASS:** Four files exist, are nonempty Markdown documents, explicitly state `PROPOSED / NOT ADOPTED`, and contain REUSE/EXTEND/BUILD discipline.
**PARTIAL:** Ownership alignment reviewed conceptually; formal comparison against current repository and historical same-version revisions is not completed.
**NOT_TESTED:** Runtime, event ordering, time/replay equivalence, scene teardown, actual browser visuals, UI/input and performance.

**STOP:** No edits to accepted TSA contracts or source repositories. Next draft: `gameplay/02_INPUT_AI_PHYSICS_HANDLING.md` after review of actual relevant ownership boundaries.
