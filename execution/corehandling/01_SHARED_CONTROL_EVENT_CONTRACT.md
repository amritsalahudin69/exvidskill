# TSA — SHARED CONTROL & EVENT HANDLING CONTRACT

**Contract ID:** `TSA-SHARED-CONTROL-EVENT`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Scope:** HTML film/animation and HTML game projects, independent of Canvas 2D, Three.js, or another chosen renderer.  
**Authority:** Supplements, never supersedes, the approved TSA character, motion, spatial, film, episode, and game-specific contracts.  
**Activation:** Only when explicitly selected for a project or approved as an active companion contract.

## 0. Purpose and non-goals

Define a minimal, interoperable vocabulary for commands, events, ownership, ordering, and cross-domain reaction. Prevent duplicate mutation, double root motion, repeated audio, state leaks, and divergent film/game interpretations. This is a **semantic contract**, not a requirement to create a global event bus, framework, network transport, ECS, or rewrite an existing runtime.

Do **not** combine domain solvers: character rig/motion stays with Motion and its adapter; ground and surface with Spatial/environment/scene; film camera and story timing with Film; game rules and physical simulation with their responsible owners.

## 1. TSA execution principles

1. Goal → known-good baseline → inspect minimal dependency cone → `REUSE / EXTEND / BUILD` decision → smallest reversible change → applicable checks → evidence → STOP.
2. Preserve canonical source geometry, appearance, hierarchy, behavior, and approved story/gameplay rules.
3. Every mutable state has **one authoritative owner** at any given control boundary; other domains may request or observe changes but must not mutate that state independently.
4. Use actual API capabilities and names from the inspected repository. Conceptual schemas below are not mandatory functions to add.
5. `PASS`, `FAIL`, `PARTIAL`, `BLOCKED`, `NOT_TESTED` are scoped to specific observed gates. No visual PASS from syntax or declarative manifests.
6. New examples in the PROMPTS PDF are **candidate design patterns**, not automatically authoritative code, library, renderer, physics model, or project constraints.

## 2. Definitions: commands, events, state, and outputs

- **Command / intent:** a request to attempt a change (e.g., `MOVE`, `JUMP`, `INTERACT`, `START_SHOT`, `SET_CAMERA_TARGET`). It can be rejected or deferred. A command is **not** proof that the action occurred.
- **Event / fact:** a recorded occurrence confirmed by the authoritative owner (e.g., `JUMP_STARTED`, `CONTACT_CONFIRMED`, `OBJECT_COLLECTED`, `SHOT_ENTERED`, `WATER_IMPACT`). Downstream reactions may consume it; an event should not claim unverified physics/contact.
- **State:** the authoritative current model, including its revision/tick/time identity when needed.
- **Projection / reaction:** character pose, water ripple, camera motion, audio cue, UI update, particle effect. These derive from state/events and do not silently rewrite other owners' state.
- **Effect:** side-effect such as audio playback, file I/O, or UI notification. It may be non-reversible and needs a replay/seek policy distinct from deterministic visual state.

## 3. Responsibility and single-writer rule

| Domain | Authoritative owner | May consume | Must not silently own |
|---|---|---|---|
| Game rules | Gameplay/controller | Input intents, physics facts | Character geometry, renderer internals |
| Character pose | Character adapter + shared motion semantics | Approved action, timing, contact phase | Terrain data, film camera, scene clock |
| World trajectory | One **declared** owner per action, per active Motion root policy | Approved move/action, path, collision result | Second concurrent root translation |
| Physical collision/integration | Existing physics or scene integration owner, declared explicitly | Shapes, forces, input, world state | Canonical rig, visual source identity |
| Surface/world data | Environment/surface provider | World queries/time-dependent platform state | Character support-probe geometry |
| Camera | Game camera controller **or** film shot director, as mode-specific authority | Target, shot specification, bounds, game state | Actor state, game rules |
| Audio | Audio cue/lifecycle owner | Committed events and film timeline cue definitions | Authoritative game or film state |
| Rendering/materials | Existing render integration owner | Material assets, lighting profile, visual state | Destructive recolor of canonical source |
| UI | UI/view controller | Read models/events, user controls | Unmediated gameplay or film state mutations |

A domain can combine multiple responsibilities in a small existing implementation, **provided the ownership remains unambiguous**. Do not create separate modules solely to satisfy this table.

## 4. Minimal event/command envelope (conceptual)

Use a typed object, existing functions, or another demonstrated mechanism. Do not force JSON serialization when the runtime does not need it.

```json
{
  "kind": "event",
  "type": "CONTACT_CONFIRMED",
  "id": "scene-02:actor-7:tick-150:contact-1",
  "source": "spatial-integration",
  "subjectId": "actor-7",
  "timeDomain": "FIXED_STEP_SIMULATION",
  "time": 2.5,
  "sequence": 150,
  "payload": { "surfaceId": "platform-A" }
}
```

**Required semantics only where relevant:** kind/type, source/owner, subject, time-domain identity, unique occurrence identity (especially for one-shot effects), deterministic ordering key when multiple producers exist, and typed payload. `id` format is an example, not a universal ID generator. Never fabricate `CONTACT_CONFIRMED` from a merely attempted move.

## 5. Routing and ordering

1. Normalize external input into intent; validate it with the responsible owner (game rules or approved film timeline).
2. The owner accepts/rejects the command and commits the authoritative state transition.
3. Only after commit, publish factual event(s) describing the transition.
4. Consumers apply local reactions (pose, audio, water, camera feedback, UI) according to their own permissions.
5. When two events affect the same owner/state in one logical step, use an explicitly declared order; do not rely on incidental callback or async completion order.
6. Same occurrence must not be applied twice to the same non-idempotent consumer. Scope de-duplication by event identity **and** playback/session/epoch as appropriate.
7. No mandatory global queue. Reuse existing direct calls, local dispatch, or bus depending on current architecture. Never introduce cross-domain cyclic dispatch that causes the same transition to recursively re-trigger itself.
8. Event handling must not launch unbounded async work or duplicate animation loops; scene teardown cancels or invalidates pending reactions.

## 6. Film versus game authority

- **Film:** approved story/shot timeline owns scripted intent. `setTime(t)` recomputes correct visible state on arbitrary forward/backward seek. One-shot real audio and effects require an explicit playback policy; seek must not retrigger historical cues indiscriminately.
- **Game:** real-time player/AI inputs are nondeterministic external stimuli until recorded. Gameplay rules and simulation own accepted state. Do not demand arbitrary `setTime(t)` for an unrecorded live game.
- **Replay:** requires a known initial state/checkpoint, recorded accepted inputs/events (define authoritative record type), simulation version, deterministic randomness where needed, and stable ordering. Precise clock, checkpoints, and replay reconciliation belong to `02_TIME_SIMULATION_REPLAY_CONTRACT.md` (future companion); this document does not pretend to specify a full replay engine.
- **Hybrid game-to-video capture:** record or derive the authoritative action stream; do not claim a recorded MP4 enables deterministic gameplay re-simulation.

## 7. Cross-domain examples (non-normative)

**Jump:** `JUMP` intent → gameplay checks availability → authoritative controller accepts → `JUMP_STARTED` → character pose and trajectory follow the declared owner → spatial verification emits `CONTACT_CONFIRMED` on legitimate landing → audio may play one landing cue. No root displacement applied twice.

**Water impact:** authoritative collision detects contact → `WATER_IMPACT` fact → water domain computes ripple from impact data → audio cues and particles react. Water rendering must not become owner of physics or character placement.

**Film shot:** shot timeline commits `SHOT_ENTERED` → camera updates from approved shot specification → character and visual effects evaluate their own state at the given film time. Seeking backward reconstructs the shot state rather than replaying all enter-event side effects.

## 8. Lifecycle boundaries

Every domain participating in a scene must declare **equivalent behaviors where applicable** for initialization/ready, active update, pause, reset/seek (if supported), scene switch, and dispose. APIs may differ across implementations; a missing capability must be marked unsupported, never faked with an empty function.

- `reset` restores a documented initial state, clears relevant outstanding intent/effects, and does not accumulate transformations.
- `pause` prevents new logical simulation progression; UI or rendering may continue only if intended.
- Scene switch invalidates old session/epoch reactions, prevents stale async callbacks, audio repeats, and duplicate render loops.
- `dispose` releases **owned** resources only. Shared renderer, shared assets, and environment resources are not disposed by a character adapter.
- Detailed lifecycle order and cancelation go into `03_DOMAIN_LIFECYCLE_HANDSHAKE.md` (future companion).

## 9. Conflict resolution and governance

1. Explicit approved project requirements and source assets take precedence in their own domain; refer to exact governing contract precedence when present.
2. When an owner conflict occurs (e.g., scene and physics both translating the same actor), report the exact conflicting controls and stop the affected action. Do not introduce a silent priority race.
3. Film/character/spatial domain contracts remain authoritative for their specialized invariants.
4. **Document version strings or filenames are not proof of content recency.** Inspect actual bytes/hash and semantic changes, status/adoption, companion links, provenance and user approval. Two files with equal version but different hash are distinct revisions pending reconciliation. Equal hash under different filenames is a duplicate, not two competing semantic contracts.
5. Never assume a proposed or draft contract supersedes an adopted one. Record unresolved conflicts as `BLOCKED` for the affected change only.

## 10. Bounded acceptance gates

| Gate | Check | PASS evidence |
|---|---|---|
| C0 — Source/ownership | Actual APIs, owner table, changed dependency cone | Paths/symbols and one writer per state verified |
| C1 — Intent/fact correctness | Accepted vs rejected command | Rejected command causes no committed action event |
| C2 — Ordered dispatch | Competing events in same step | Result matches declared order across repeated runs |
| C3 — Exactly-once side effects | Replay/duplicate occurrence and scene epoch | No duplicate sound/effect or state mutation for same occurrence |
| C4 — Cross-domain boundary | Jump, water impact, camera, or another in-scope event | Consumers react without stealing owner state |
| C5 — Lifecycle | Pause/reset/scene exit/teardown relevant to changed code | No old callbacks, duplicated loops, persistent transforms or leaked owned resources |
| C6 — Runtime and visual | Browser test for affected production path | No new exceptions; outcome and framing/motion inspected when visual scope applies |
| C7 — Scope and regression | Diff/source hashes and targeted previously passing behavior | Only intended reversible changes; affected baseline preserved |

Gates are **applicability-based**: do not impose water, sound, UI, or gameplay on a film that does not use them. A purely documentary change requires only static cross-contract consistency; it does not earn runtime or visual PASS.

## 11. Stop conditions

- `PASS` only for applicable gates tested on identified source/build with evidence.
- `PARTIAL` when relevant coverage remains untested but progress is genuine.
- `BLOCKED` when authoritative owner, missing necessary source, incompatible API, or required replay assumptions cannot be established.
- `FAIL` when tested acceptance is violated. Fix only the smallest responsible domain, rerun relevant tests, then stop.
- Do not perform a full repository scan, replace a working engine, or create more contracts as a response to one localized failure.

## 12. Required report

```text
GOAL / MODE: FILM | GAME | HYBRID
SOURCE / HASH / ACTUAL RUNTIME:
EXISTING CONTROL PATH AND REUSE|EXTEND|BUILD EVIDENCE:
AUTHORITATIVE OWNERS AND ROOT POLICY:
COMMANDS / COMMITTED EVENTS AFFECTED:
FILES CHANGED:
C0–C7 (applicable only): PASS | PARTIAL | FAIL | BLOCKED | NOT_TESTED + evidence
OPEN BLOCKERS / UNSUPPORTED:
STOP: REACHED | BLOCKED
```

## 13. Adoption rule

This document is a **candidate**. Approval requires (a) static consistency against actual current TSA contracts and source hashes, (b) one small film path and one small gameplay path demonstrating owner/dispatch/lifecycle rules, and (c) no regression to accepted canonical, motion, spatial and story behavior. Until then, do not elevate its status or claim the TSA score improved.
