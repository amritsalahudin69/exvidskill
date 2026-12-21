# TSA — AUDIO, SFX & MUSIC HANDLING CONTRACT

**Contract ID:** `TSA-PRESENTATION-AUDIO-SFX-MUSIC-HANDLING`  
**Version:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Location:** `TSA protocol/presentationhandling/02_AUDIO_SFX_MUSIC_HANDLING_CONTRACT.md`  
**Scope:** Browser-based HTML games, interactive simulations, character previews, and HTML/Three.js films **where audio is required by the approved brief**.  
**Sibling:** `01_UI_INTERACTION_FEEDBACK_CONTRACT.md` (candidate).  
**Companions:** `../corehandling/01_SHARED_CONTROL_EVENT_CONTRACT.md`, `../corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md`, `../corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md`; `../gameplayexecution/01_GAMEPLAY_EXECUTION_CONTRACT.md`, `../gameplayexecution/02_INPUT_AI_PHYSICS_HANDLING.md`, `../gameplayexecution/03_GAMEPLAY_RUNTIME_QUALITY_GATE.md` (candidates; not automatically active).  
**Existing authorities:** Approved project/Story Bible; TSA Film Breakdown and Execution; Film Visual & Cinematic Quality; HTML Film Runtime; approved canonical sources and soundtrack/recording rights.

---

## 0. GOAL, LIMITS & TSA INVARIANTS

Define evidence-based **audio source authority, cue/event mapping, scheduling, mixing, spatial audio and lifecycle cleanup**, without allowing audio to become a second gameplay rules engine, physics authority or independent film clock.

1. A cue is triggered by an **approved timeline event** or a **confirmed gameplay/UI event**; intent alone does not prove hit, landing, score or success.
2. One declared audio owner manages each actual playback instance. Legitimate polyphony is allowed, but duplicate consumption of the same event occurrence is not.
3. Pausing, resetting, seeking, replaying, changing scenes and disposing must not create duplicate music, old one-shot floods, stuck ambience, lost settings or stale callbacks.
4. No new audio framework/engine may be built by default. First inspect existing code and select `REUSE`, `EXTEND` or `BUILD` based on actual missing capability.
5. The final audio experience must be assessed by **actual playback/listening and, when relevant, captured export**. Syntax PASS and asset-load PASS do not establish audio quality.
6. A project explicitly requiring silence or no VO remains silent. Audio is optional unless the approved brief specifies otherwise.
7. **Existing TSA film VO policy remains authoritative:** the supplied Cinematic Quality contract prohibits AI-generated narration and default SpeechSynthesis, requires the user's final VO recordings and separate VO integration. Do not silently override this with examples from the PROMPTS PDF.
8. Do not use audio for which rights or applicable attribution cannot be supported when licensing matters for delivery.

**Non-goals:** universal synthesizer, procedural music composer, DAW, required audio bus hierarchy, new event bus, mandatory reverb engine, microphone recorder, mandatory Web Audio API conversion, or mandatory spatial effects for all projects.

## 1. SOURCE-FIRST AUDIT

Use TSA sequence **Goal → known-good baseline → minimal dependency cone → REUSE/EXTEND/BUILD → explicit owners and acceptance → minimal reversible patch → targeted browser/listening validation → evidence → STOP**.

Inspect only relevant sources:

- Target mode: `GAME`, `FILM_PREVIEW`, `FILM_EXPORT`, `INTERACTIVE_SIMULATION`, or `CHARACTER_PREVIEW`.
- Approved audio brief: silence/VO/dialogue/music/SFX/ambience, permitted sources and cues, audio output requirement.
- Actual sound files, format/codec, duration, licensing, offline/dependency limits and hashes where applicable.
- Existing `AudioContext`, `HTMLMediaElement`, AudioBuffer, audio graph, gain routing, cue loaders and callback subscriptions.
- Authoritative time model, relevant gameplay/physics events or film timecodes, scene ownership and render/capture pipeline.
- Current ability for user-gesture unlock, mute/volume, spatial emitter/listener, pause/seek/replay, transition and disposal.
- Known-good source and previous accepted evidence, target browser/device and relevant test paths.

Record exact inspected paths/symbols and classify `REUSE`, `EXTEND`, or `BUILD`. Missing code in one scene does not prove absence in the shared runtime.

**Revision tracking:** filename/version may be unchanged even if contents were updated. Verify **actual content hash, semantic diff, provenance, approval and companion references**, never merely the version header.

## 2. STATE/PLAYBACK OWNERSHIP

| Concern | Source of truth | Audio responsibility | Forbidden |
|---|---|---|---|
| Legal action, score, hit, collection | Gameplay rules + confirmed physics facts | Consume committed events | Sound effect awards points or asserts collision |
| Story, shot and narration timing | Approved Story Bible and film clock | Follow authorized timecodes | Audio timer drives story state |
| Active voices, cue instances, mix levels | Audio owner | Playback, cancellation, bus routing | Duplicate independent cue owners |
| Pause/reset/seek/scene lifecycle | Host/clock/scene | Reconcile or cancel owned audio | Audio starts another render loop |
| Mute/volume UI | User intent + audio mixer | Commit setting and reflect state | UI rerender replays sounds |
| Spatial listener | Scene/camera owner | Read transform and orient listener | Audio moves camera or character |
| Water/ripple/VFX | Physics/environment/effect owner | Play cue on confirmed contact | Audible splash used as proof of impact |

Example causal chain: `JUMP_REQUEST → RULE_ACCEPTED → SIMULATION → JUMP_STARTED → SFX(JUMP)`. For a collision: `WATER_IMPACT_CONFIRMED → audio + water state + particle + camera` as independent consumers. The sound never commits the physics event.

## 3. CUE MANIFEST & CATEGORIES

Use existing project config or a minimal cue registry; do not require a new JSON format if equivalent implementation exists.

Recommended fields when meaningful: `cueId`, `sourceAsset`, `sourceRights`, `category`, `trigger`, `eventOwner`, `priority`, `gain`, `loop`, `startStopPolicy`, `cooldownOrOverlapPolicy`, `spatialMode`, `seekPolicy`, `fallback`, `acceptance`.

| Category | Examples | Trigger |
|---|---|---|
| `SFX_ONE_SHOT` | Landing, UI click, collision, score, collect | Confirmed event or authorized local UI feedback |
| `LOOP` | Engine, waterfall, wind, footsteps only when explicitly modeled as loop | Authoritative state start/change/stop |
| `MUSIC` | Title, gameplay, battle, success, film score | Approved scene/phase or timeline |
| `AMBIENCE` | Day/night, rain, forest | Scene/environment state |
| `VOICE` | User-supplied VO, approved dialogue | Approved narrative/audio asset |
| `PROCEDURAL_SFX` | Original synthesized hit/noise | Explicitly authorized and reproducible |
| `SPATIAL_SFX` | Positional impact/footsteps | Confirmed event + source/listener transforms |

A single confirmed event occurrence is processed once by default. Multiple real events may play the same asset; polyphony is a separately bounded policy. If cue variants are random and deterministic replay is promised, seed or record the actual selection.

## 4. BROWSER AUDIO UNLOCK & RESILIENCE

Browsers often restrict audible playback until a user gesture. Never pretend an autoplay attempt succeeded.

1. Record whether sound requires a trusted `Start`/`Play` gesture, and distinguish preview from offline/automated capture.
2. Handle suspended contexts, `resume()`, failed `play()` promises, unsupported formats, missing files and decode failures.
3. Give pre-unlock cues a bounded policy: discard obsolete one-shots; restore currently applicable music/ambience without dumping a backlog.
4. Preload near-term required audio, lazy-load unrelated assets if necessary, cancel obsolete loads and bound memory/voice count.
5. Offline-promised HTML must not depend on remote sound files/CDNs without explicit exception.
6. Distinguish `SILENT_ALLOWED` from `REQUIRED_AUDIO_BLOCKED` based on the approved brief.

## 5. THREE TIME MODES AND SEEK/REPLAY POLICIES

### A. Game / fixed-step simulation

Game state and the accepted event/tick own logical occurrence. Audio scheduling can use the audio clock for low-latency output, but audio callback timing does **not** become authoritative for score, physics or movement. Late events have an explicit bounded drop/defer policy.

### B. Film / absolute timeline

The film clock owns authoritative time. Audio cue start/end aligns with approved narrative timeline, including scene-local vs global offsets. Calling `setTime(t)` may reconstruct media state, but **must not retroactively play every transient SFX that preceded t**.

### C. Recorded replay/capture

State reconstruction is separate from audible forward playback. Replayed forward crossings may sound again in a **new playback epoch**, while same-epoch repeated evaluation or scrubbing must not duplicate sounds or score commits.

Recommended cue policies (semantic, not mandatory API names):

- `FORWARD_CROSSING`: one-shot at confirmed forward event crossing;
- `STATEFUL`: continuously correct music/ambience restored to the selected state;
- `SUPPRESS_ON_SCRUB`: no sound while seeking state;
- `CONTINUOUS_TRACK`: correct media position for voice/music when supported;
- `MANUAL_UI`: user interaction rather than scene rerender.

Distinguish simulation pause, media pause, UI overlay pause and mute. On resume, re-align to current authoritative state/time, do not replay expired transient cues.

## 6. MIXING, MUSIC AND AUDIBILITY

One mixer/audio owner handles levels and active cue management. Use named logical buses only when needed (`MASTER`, `SFX`, `MUSIC`, `AMBIENCE`, `VOICE`) rather than forcing a complex node graph.

- Master/category/individual gain, mute, loop boundaries and scene persistence are explicit.
- Dialogue/VO intelligibility takes priority when approved. Ducking may be used where justified; no forced global ducking implementation.
- Avoid clipped mix, uncontrolled simultaneous impacts, sudden bursts, and unintended multiple music tracks.
- Crossfade or hard-cut music only according to story/game intent. Each transition has an owner and bounded completion.
- Set **project-specific** loudness, true-peak or synchronization tolerances before claiming quantitative PASS; do not invent universal LUFS/dBFS values.
- Mute/unmute must affect audio output without changing gameplay truth. Old one-shot cues must not accumulate while muted.
- Performance limits (voice count, buffer memory, decoder work) should be grounded in required target hardware, not guessed.

## 7. SPATIAL AUDIO (CONDITIONAL)

Use spatial audio only when the user's game/film benefits from positional cues; 2D SFX/music is valid.

1. Emitter/listener transforms come from actual world/camera state. Never infer world units from visual appearance alone.
2. Declare attenuation/rolloff, positional update rate, listener forward/up axes, source orientation and camera mode if relevant.
3. On cinematic cuts, seek/reset or listener change, prevent unexplained pan and gain discontinuity.
4. Occlusion, reverb, underwater filtering and doppler are optional; no physically accurate claim without tests.
5. Shared AudioContext remains host-owned; a scene may release only its own emitters, voices and listeners.

## 8. LIFECYCLE, CANCELLATION AND DISPOSAL

- At scene start, create/attach only required resources and wait for actual readiness. Audio may remain suspended pending a legal user gesture.
- Maintain scene/session **epoch or equivalent token**. Cancel pending loads/timers from old epochs before a new scene can play their cues.
- Remove duplicate event listeners and completed voices; do not register another listener on every play/reset.
- At `pause`, freeze/suspend according to scope; at `reset`, stop stale cues and reconstruct appropriate ongoing sound state.
- At `sceneSwitch`, preserve global background music only when intentionally specified; stop departing scene-owned audio.
- At `dispose`, release owned media elements/nodes/streams and remove handlers. **Do not close a host-shared AudioContext** from a character or scene adapter.
- Do not introduce extra `requestAnimationFrame` loops to update audio when the existing scene orchestration provides transform/state updates.
- Irreversible side effects (remote purchase, upload, score change) must never be dispatched by audio playback or replay.

## 9. VO POLICY, SOURCE RIGHTS AND PDF REUSE

Film VO must follow the current approved project and existing TSA film policy: user provides final VO recordings; no default synthetic narration or SpeechSynthesis. If a future task explicitly requests a different source/voice workflow, first resolve the conflict with the active film authority; do not silently replace it.

Preserve source/file/license provenance where known. Procedural original SFX are permitted only when allowed by project and applicable rights. The PROMPTS PDF examples can inspire *implementation patterns*—e.g. impact sound, spatial emitter, simple synthesized cues—but are **not** universal contracts for every soundtrack or narration method.

## 10. FAILURE CLASSIFICATION

| Failure | Inspect first | Forbidden shortcut |
|---|---|---|
| Silent playback | Unlock state, play promise, asset load, mix bus | Declare PASS from successful imports |
| Duplicate hit/footstep | Event ID, subscriber count, active cues, epoch | Mute all SFX |
| Music persists after reset | Ownership, stop policy, stale timers | Close shared context arbitrarily |
| Old cues flood on seek | Forward crossing vs state reconstruction | Remove seeking altogether |
| VO drift | Film time mapping, media offsets, pause/capture behavior | Shift unrelated shots |
| Wrong spatial location | Camera listener, source world transform, forward axis | Rotate canonical character geometry |
| Distorted loudness | Gain stages, clipping, overlapping voices | Pretend waveform visually looks correct |
| Replay mismatch | Source version, event ordering, RNG variation, playback policy | Claim numerical state equals audible fidelity |
| Missing/offline audio | File path, codec/rights/package | Substitute unapproved music |

Find the first unique reproducible error and modify only its responsible layer. Preserve other accepted behavior.

## 11. BOUNDED QUALITY GATES A0–A10

Each applicable gate reports `PASS | PARTIAL | FAIL | BLOCKED | NOT_TESTED | NOT_APPLICABLE` with actual scope and evidence. `NOT_APPLICABLE` requires an explicit legitimate reason.

| Gate | Evidence required for PASS |
|---|---|
| **A0 — Source/rights/ownership** | File inventory, authorization/provenance, required audio scope, actual time mode, mixer owner |
| **A1 — Browser playback/unlock** | Sound actually starts in target browser after permitted gesture; errors handled |
| **A2 — Event/cue fidelity** | Authorized event produces correct cue; illegal or uncommitted action cannot produce false success cue |
| **A3 — Dedupe/polyphony** | Same occurrence not double-played; legitimate overlaps follow declared policy |
| **A4 — Lifecycle** | Pause/resume/reset/sceneSwitch/dispose leave no stale or duplicate voices/listeners |
| **A5 — Seek/replay** | Scrubbing suppresses historical one-shots; forward replay follows cue policy |
| **A6 — Sync** | Key impacts/VO/music align with visual/capture events within predeclared tolerances |
| **A7 — Mix/listening** | Actual output audited for audibility, intelligibility and clipping on named playback conditions |
| **A8 — Spatial (if required)** | Tested listener/emitter orientations, distance/pan and representative viewpoints |
| **A9 — UI controls** | Mute/volume/feedback reflect mixer state; UI rerender causes no new cue |
| **A10 — Delivery/regression** | Served/tested/delivered artifact hashes match; affected regression checks pass |

No `A1`, `A6`, `A7` or `A8` PASS without executed audio evidence; a screenshot or script inspection does not establish audible quality. Missing required audio is `FAIL` or `BLOCKED`, not `NOT_APPLICABLE`.

### Targeted examples

- **Game:** user gesture → jump → valid land → one corresponding SFX → pause → resume → reset.
- **Sport game:** attempted swing vs actual ball contact → hit sound only on contact → score state authoritative → replay without duplicate scoring.
- **Water:** true contact → one impact event → surface simulation + splash + SFX follow independent owners.
- **Film:** direct seek → no transient flood; forward playback → synchronized music/SFX and user-supplied VO where required.
- **Scene switch:** previous ambience stops, approved global music persists/crossfades, callback from old epoch does not play.
- **Offline output:** required audio plays without network where offline delivery is promised.

Run the **smallest representative subset** matching the task's relevant changes. Engine-level certification does not need repetition for every film shot or audio cue if unchanged evidence is applicable.

## 12. REQUIRED EXECUTION REPORT AND STOP

```text
OBJECTIVE / PRODUCTION MODE:
APPROVED AUDIO POLICY / REQUIRED CUES:
SOURCE FILES, RIGHTS, HASHES:
REUSE | EXTEND | BUILD + INSPECTED PATHS:
AUDIO OWNER / MIXER / CLOCK / SCENE EPOCH:
EVENT-TO-CUE MAPPING / SPATIAL MODE:
SEEK, REPLAY, PAUSE, MUTE & DISPOSAL POLICY:
TESTED BUILD/URL/HASH / BROWSER / HARDWARE:
PREDECLARED SYNC, LOUDNESS OR PERFORMANCE THRESHOLDS:
A0–A10: PASS / PARTIAL / FAIL / BLOCKED / NOT_TESTED / NOT_APPLICABLE:
ACTUAL LISTENING / CAPTURE EVIDENCE:
CHANGED FILES / REGRESSION:
REMAINING BLOCKERS:
STOP: REACHED | BLOCKED
```

**Stop** when the required cues, timing, lifecycle, listening evidence and delivery identity satisfy the declared scope, or when one specific blocker is proven. Do not add arbitrary synthesis, library migrations, broad device sweeps or unrequested polish beyond the goal.

## 13. ADOPTION AND CROSS-CONTRACT BOUNDARY

This is a **candidate production standard**, not certification of any audio runtime or permission to change user projects.

- Film Breakdown/Execution govern story and shot intent; Game Execution governs game workflow.
- Core Handling governs event ownership, logical time/replay and lifecycle where selected.
- UI Interaction governs presentation and user control affordances; the audio owner applies mixer changes.
- Motion and Spatial govern character body/contact and environment support; audio consumes state but never owns it.
- Verify **actual source content and semantic revisions**; documents may be updated without version number changes.
- Adopt explicitly only after focused static consistency review and representative browser/listening evidence. No automatic promotion to `ACTIVE` or `PASS`.

**End of draft. No existing TSA repository, canonical assets or accepted production contracts were changed.**
