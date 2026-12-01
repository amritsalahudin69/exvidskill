# TSA — SIX-CONTRACT CROSS-AUDIT (Core Handling + Gameplay)

**Audit date:** 2026-12-01  
**Status:** DOCUMENT CONTENT REVIEW COMPLETE / REMEDIATIONS PROPOSED / NO ADOPTION  
**Scope:** Six current candidate contract files supplied in this conversation. This is a content/hash snapshot, not validation of the user's local `TSA protocol/` repository, historical same-version edits or any real game/film runtime.

## 1. Source fingerprint (actual bytes)

| Folder | File | Lines | SHA-256 |
|---|---|---:|---|
| corehandling | `01_SHARED_CONTROL_EVENT_CONTRACT.md` | 152 | `9c105befc99dcebf6823f754c45f88df54253482912d6bc612e4b0637729ba00` |
| corehandling | `02_TIME_SIMULATION_REPLAY_CONTRACT.md` | 189 | `8cd9b9937d806b2a08224229dac7f31665d053f129ce14499cb16a0fba725272` |
| corehandling | `03_DOMAIN_LIFECYCLE_HANDSHAKE.md` | 228 | `6aab5b9e19210716574ac0a449bcd4169a8a880b8bde7d26376958ebb25e82c3` |
| gameplay | `01_GAMEPLAY_EXECUTION_CONTRACT.md` | 233 | `374b56927c02420473574410a06cab0aa429f05224e155a566fb7a16b645ab9d` |
| gameplay | `02_INPUT_AI_PHYSICS_HANDLING.md` | 242 | `e538b5d1fddb96d4629c14b47ec979505cb8d3e64e59e726217d039356109285` |
| gameplay | `03_GAMEPLAY_RUNTIME_QUALITY_GATE.md` | 210 | `b3067f77c221aeb658afa61107612f5fa20b03b2f41d5081e84fcf348947a57a` |

## 2. Responsibility map — pass at architecture level

| Responsibility | Authoritative candidate | Boundary |
|---|---|---|
| Command/event semantics, owner identity, dedup/order | `corehandling/01` | Does not implement a new global event bus |
| Film clock, simulation ticks, replay provenance | `corehandling/02` | Does not force live game to seek like film |
| Init/ready/pause/reset/switch/dispose and stale callbacks | `corehandling/03` | Does not replace host/character own lifecycle code |
| Goal-to-playable-game production workflow | `gameplay/01` | Does not replace Film Master Execution |
| Input + AI intent + physics/rules/motion handoff | `gameplay/02` | Does not own other domains' internals |
| Evidence/gates for delivered game build | `gameplay/03` | Does not implement gameplay systems |

**PASS (static conceptual):** All six are marked `PROPOSED / NOT ADOPTED`; source-first REUSE/EXTEND/BUILD; canonical-source protection; root owner single-writer; conditional applicability; hash-aware governance; live game is not equivalent to deterministic film.

## 3. Findings and smallest recommended corrections

### F1 — PHASE ORDER UNDER-SPECIFIED (HIGH; clarify before adoption)

- `corehandling/01` §5 describes owner accept/reject + state commit *before* publishing events.
- `corehandling/03` §5 describes rule/state commit → motion/physics/contact resolution → committed events.
- `gameplay/02` §3 explicitly separates accepted command, simulation/contact fact, final gameplay outcome commit.
- `corehandling/02` §5 similarly provides an illustrative simulation tick order where gameplay transitions occur before physics.

**Resolution:** Declare **two distinct commit classes**, not two competing rule owners:

1. `COMMAND_ADMISSION` (rules preconditions): command accepted/rejected/queued; may commit an `ACTION_STARTED` transition, but not a final physical hit/score.
2. `WORLD_STEP` (single authorized trajectory/physics owner): simulate and confirm contacts according to current source architecture.
3. `OUTCOME_COMMIT` (rules owner): score/hit/landing/collection changes only after required confirmed facts.
4. `PROJECTION` (camera/audio/UI/water VFX): reacts to outcome/contact event IDs and owned state.

Not every command requires physics; pure menu/UI actions may commit immediately. An authored film timeline may directly evaluate logical state at absolute time without invoking game phases. Mark the pipeline **dependency-order semantics, not mandatory engine call topology**. Record any same-tick arbitration in project rules.

### F2 — DUPLICATED VALIDATION AUTHORITIES (MEDIUM; edit wording)

- `gameplay/01` has execution stages `G0–G6` and production acceptance `V0–V9`.
- `gameplay/02` has domain conformance checks `H0–H9`.
- `gameplay/03` has overall delivered-build quality gates `G0–G11`.

These can be valid if roles are explicit; currently similar headings risk an agent rerunning all matrices and misreporting final results. **Resolution:**

- Gameplay `G0–G6` = workflow milestones only, **not** independently repeated QA suites.
- Gameplay `V0–V9` = *routing/checklist mapping* to corresponding `gameplay/03 G0–G11`; do not certify `PRODUCTION_READY` from `V` alone.
- Input/AI/Physics `H0–H9` = specialized domain evidence, invoked only for affected capabilities; feed summary/evidence into overall QA.
- `gameplay/03 G0–G11` = **single final gameplay acceptance verdict**. Make this wording explicit in all three files. Beware label `G0` reused across documents; always prefix with document ID (e.g., `GP-EXEC:G0` vs `GP-QA:G0`).

### F3 — REPLAY EVENT RE-APPLICATION AMBIGUITY (MEDIUM; specify per-channel delivery)

- `corehandling/01` §5 says dedup non-idempotent consumers per event and epoch.
- `corehandling/02` §6 and §8 specify replay reconstruction and suppression of irreversible side effects.
- `corehandling/03` §7 requires reconstructing scene effects without historical audio replay.

**Resolution:** Distinguish `STATE_RECONSTRUCTION` (authoritative pure/restorable state), `PLAYBACK_EFFECT` (audible/visible one-shot at forward playback), and `EXTERNAL_IRREVERSIBLE` (network/achievement/purchase; blocked on seek/replay unless explicitly authorized). Replay epochs permit legitimate re-listening on new forward playback, while never multiplying game state or causing external actions. Specify delivery keys by `(occurrenceId, epoch, consumer, channel)` as **semantics only**, not a mandatory shared data structure.

### F4 — OPTIONAL DOMAIN SEMANTICS NEED A PRECISE OWNER (LOW-MEDIUM)

- Gameplay `gameplay/02` §7 places water ripple and splash as effects; some games may model **physically authoritative water** (buoyancy/waves affecting actor trajectory).
- `corehandling/03` §10 covers presentation-only material/water example.

**Resolution:** Classify each water subsystem as (A) visual disturbance consumer, (B) authoritative simulation owner with own fixed-step state and physics coupling, or (C) mixed mode with explicit bidirectional data boundaries and no cyclic unbounded updates. UI/audio/material contract must not take over physics-owned water state.

### F5 — PERFORMANCE AND CONDITIONAL FAIL LABELS (LOW)

- `gameplay/03` G10 correctly requires predeclared target platform/thresholds, but no initial reference profile is required when a task has **no performance requirement**. Make the status `NOT_APPLICABLE` or `NOT_TESTED` rather than silently assume any FPS target.
- In `gameplay/03` §3.1, clarify that a critical *required* gate cannot be `NOT_TESTED` for `PRODUCTION_READY`, while an optional absent domain is `NOT_APPLICABLE` with reason; do not allow this to mask missing gameplay requirements.

### F6 — COMPANION LINKS/CANDIDATE REFERENCES (LOW)

- Some first/second drafts still describe third companion as 'future' even though a third candidate now exists (`corehandling/01` §8, `corehandling/02` §9). This is editorial staleness, not a functionality conflict.
- Six candidate files live across two **staging paths** in this session. Update companion paths after placement under the user's intended `TSA protocol/` root; do not infer that the local repository has been modified.

## 4. Cross-domain gates to verify before adoption (not run)

1. **Film:** `setTime(A) → setTime(B) → setTime(A)` retains camera, character, scene effects and story; no historical VO/SFX duplicates; browser play/pause/reset and switching pass.
2. **Game:** input → legal-action admission → physics/contact → outcome → UI/SFX; illegal attempts do not increment score; repeated event IDs do not double-apply.
3. **Game restart:** held key/focus loss, pause/resume, reset, level switch, stale asset load; no orphan loops/listeners.
4. **Replay:** same initial state and recorded accepted inputs reproduce selected state checkpoints; different display frame pacing does not change authoritative state within declared tolerance.
5. **Shared source:** dispose one character/scene; shared canonical meshes/materials and environment still work for remaining users.
6. **Optional water/audio:** one confirmed impact produces one state disturbance and one allowed sound cue; effects cannot become owner of physical collision.

## 5. Decision and stop line

**Static architecture status:** `PASS_WITH_REMEDIATIONS` (proposed term for this audit only; not a production gate status).  
**Contract consistency/adoption status:** `PARTIAL` pending F1–F3 semantic clarification, F4–F6 editorial/boundary tightening, and actual repository/historical-content comparison.  
**Game/film runtime status:** `NOT_TESTED`.  
**Measured TSA production score:** `UNKNOWN`. Original estimated 7.6/10 document completeness is not recalculated merely because new drafts exist.

**Next authorized step:** perform the *smallest textual amendments* to six candidate documents or approve targeted companion addenda, then repeat static cross-contract validation. Afterwards design `presentationhandling` as a separate functional folder for UI, audio/SFX, camera, and material/VFX without duplicating core event/time/lifecycle or gameplay authority. Do not create an engine/skill or mutate accepted source assets as part of this audit.
