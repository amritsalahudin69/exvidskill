# TSA — UI INTERACTION & FEEDBACK CONTRACT

**Contract ID:** `TSA-PRESENTATION-UI-INTERACTION-FEEDBACK`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Primary location:** `TSA protocol/presentationhandling/01_UI_INTERACTION_FEEDBACK_CONTRACT.md`  
**Applies to:** HTML games, interactive simulations, development viewers and cinematic/educational HTML films **only for UI explicitly authorized by the project's brief**.  
**Companion candidates:** `../corehandling/01_SHARED_CONTROL_EVENT_CONTRACT.md`, `../corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md`, `../corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md`, `../gameplayexecution/01_GAMEPLAY_EXECUTION_CONTRACT.md`, `../gameplayexecution/02_INPUT_AI_PHYSICS_HANDLING.md`, `../gameplayexecution/03_GAMEPLAY_RUNTIME_QUALITY_GATE.md`.  
**Existing authorities retained:** Approved project brief/Story Bible, canonical assets, TSA Master Film Execution, Film Visual & Cinematic Quality, HTML Film Runtime, and any source-specific UI/visual style instructions.

## 0. Objective and non-goals

Define the reusable **UI handling boundary** for player commands, feedback, menus, HUD, overlays, controls, accessibility, responsive layout and presentation lifecycle. UI may display committed world/game/film state and request changes through an authorized command path. UI is **not** automatically a game-rule owner, physics authority, timeline owner or canonical-character editor.

This contract is deliberately **renderer-agnostic**: DOM/CSS, Canvas 2D, Three.js overlays, Web Components and an existing project's framework are acceptable if justified by the actual source. Do **not** force React, a new UI framework, a global state store or a universal widget library onto a working standalone HTML.

An interface is required only where the **approved output calls for interaction, feedback or production text**. A clean cinematic final frame must not inherit developer UI merely because gameplay/preview controls exist.

## 1. Source-first UI assessment

Before creating or changing UI, inspect the **narrow relevant dependency cone**:

1. Actual target mode: `GAME`, `INTERACTIVE_SIMULATION`, `FILM`, `CHARACTER_PREVIEW`, `EDITOR/DEBUG`, or named hybrid.
2. Existing UI implementation, menu/state controls, DOM/canvas owners, CSS, event listeners, screen-coordinate mapping, lifecycle and accessibility affordances.
3. The accepted brief/Story Bible: required HUD elements, title/end cards, narration/subtitles, scoreboard, pause/reset, help/settings, instructional content or **clean output without UI**.
4. Existing authoritative world/game/film state and its read API; commands that UI is permitted to issue; event/clock/reset interfaces actually implemented.
5. Input devices and supported platforms: mouse, touch, keyboard, controller, assistive technology where required.
6. Required aspect ratio, viewport sizes, DPI/pixel ratio, title/text safe areas, orientation and localization needs.
7. Visual-style authority, canonical palettes, material/lighting legibility, font availability, performance constraints and offline requirements where promised.
8. Existing test coverage and known-good screenshots/recordings; exact source and served-build hashes.

Choose and document `REUSE`, `EXTEND` or `BUILD` after source inspection. Do not claim a shared component is absent because one HTML file doesn't import it; do not scan unrelated directories.

## 2. UI roles and owner boundaries — hard rules

| Concern | Authoritative owner | UI permitted action | UI forbidden action |
|---|---|---|---|
| Rules, score, win/lose, inventory truth | Game/rules model | Read committed state, request allowed action | Increment score/mark collectible without game commit |
| Player motion or scene navigation | Gameplay/scene controller | Request move/turn/teleport if explicitly allowed | Write actor root or ignore collision |
| Time, pause, reset, replay | Clock/lifecycle authority | Issue declared commands, reflect resulting state | Create a second independent logical clock |
| Character pose and canonical material | Character/renderer adapter | Display preview and approved descriptors | Rebuild canonical rig, recolor or scale to fit UI |
| Camera pose and shot selection | Game camera/film shot owner | Request allowed camera mode | Overwrite an active film shot via uncontrolled UI |
| Audio levels / mute / subtitle preference | Audio mixer / preference authority | Request settings, reflect actual values | Replay sound merely due to UI rerender |
| Water, physics, VFX events | Physics/effect owners | Show state/cue and request authorized interaction | Declare visual ripple to be collision proof |
| UI layout, visual interaction, focus | UI owner | Render, compose, handle focus, attach/detach listeners | Commit unrelated domain state |

One UI action must travel through the approved command path. Distinguish **request** from **accepted state** and **effect**. For example, pressing `Pause` requests pause; only authoritative lifecycle confirmation turns the UI into `Paused` state.

If the existing project combines UI and game logic within one file, boundaries are still **logical**; no automatic file splitting or architecture rewrite is authorized.

## 3. Game / film / preview mode separation

| Mode | Default UI policy | Time and input implications |
|---|---|---|
| `GAME` | Required gameplay-specific HUD/menu/control feedback | State follows committed gameplay tick; controls can submit intents |
| `INTERACTIVE_SIMULATION` | Only parameters, state legend and action controls needed for the simulation | Parameter changes use declared time/solver boundary, not accidental mid-solve writes |
| `FILM_EXPORT` | **No debug HUD, buttons, FPS labels, contact markers or browser chrome** by default | Approved titles, educational text, end cards and subtitles may remain when in Story Bible |
| `FILM_PREVIEW` | Controls may exist outside capture region or behind explicit development/preview mode | Scrubbing must not trigger irreversible game actions or duplicate sound |
| `CHARACTER_PREVIEW` | Inspect modes such as orbit, front/side/three-quarter and supported actions only | Controls drive existing adapter; do not modify canonical source |
| `EDITOR/DEBUG` | Diagnostics allowed behind explicit flag | Debug state must not leak into production output |

A visually elegant HUD is still **wrong** if the brief requires a clean film. Conversely, hiding all UI in a playable game can make an otherwise functional product unusable.

## 4. UI state and feedback lifecycle

**Conceptual flow (no new event bus required):**

`USER INTERACTION → NORMALIZED UI INTENT → COMMAND ADMISSION → DOMAIN STATE COMMIT → OBSERVABLE STATE / EVENT → UI FEEDBACK`

Classify feedback explicitly:

- `PENDING`: an action has been requested but not yet committed.
- `ACCEPTED`: authoritative owner confirms execution/admission.
- `REJECTED`: a valid denial with useful, nonmisleading feedback where needed.
- `IN_PROGRESS`: action pending or streaming, with no repeated submission by accidental double-click.
- `COMPLETED`: committed domain result; not inferred from animation alone.
- `FAILED`: surfaced actual error, with safe retry semantics if supported.

The UI must not rely exclusively on event *names* when current committed state could have changed. On direct scene seek, reentry or refresh, derive the visible UI from the **current valid state snapshot**; don't reconstruct it by replaying old DOM effects blindly.

Separate **ephemeral UI state** (hover/focus, menu visibility, local layout) from **authoritative domain state** (score, pause, inventory, physics result). Persist local UI choices only if requested; never assume storage is available or permitted.

## 5. Input and action controls

1. Normalize key/pointer/touch/controller interactions using the existing input adapter where present; don't duplicate gameplay input routing.
2. Treat pressed/held/released, tap/double-click, pointer-cancel, focus-loss and device disconnect as distinct when behavior requires it.
3. Prevent default browser behavior only for explicitly owned interactions; do not block scrolling, shortcuts or accessibility navigation globally without a reason.
4. Keep interactions idempotent or debounced when duplicate submission would cause harm; disable/queue controls only with documented policy.
5. A paused screen must clearly communicate whether it blocks simulation input or only the UI panel; follow the authoritative pause mode.
6. Request scene/camera changes through the actual scene/camera API and reflect the result, rather than editing raw camera matrices from UI code.
7. Ensure touch areas, keyboard focus, visible labels and functional affordances match requested devices; avoid invisible interactions with no instructions.
8. In film export, UI input should not unexpectedly interrupt deterministic capture.

## 6. Layout, visual hierarchy and responsive handling

**UI quality is defined by actual rendered output, not DOM presence alone.**

- Establish the project's target aspect ratios and viewport safe zones before placement, including title/CTA/text areas when applicable.
- Use responsive constraints based on viewport and content, not a single hardcoded screenshot coordinate map.
- Protect essential controls, labels, faces, character numerals, scoring objects and game targets from clipping, excessive occlusion or unreadable scale.
- For world-anchored labels, project positions using the **active camera at the current frame**; test visibility/occlusion and avoid placing HUD feedback over critical action.
- Match approved visual style and maintain contrast under actual scene lighting/tone mapping; UI should not compensate for canonical color errors by mutating the asset.
- Explicitly select text hierarchy, readable type sizing and language; avoid assuming an unavailable web font will load offline.
- Handle viewport resize, orientation change and high device-pixel ratios without duplicate listeners or collapsed hit areas.
- Do not impose a universal color palette or UI framework from a single example in the reference PDF.
- For localized or dynamic text, allow length growth and avoid hardcoded string-width assumptions.

Where project-specific quantitative thresholds are required (minimum hit area, contrast ratio, occupancy or response time), declare them **before** evaluating the final UI. Do not claim standards compliance without appropriate testing.

## 7. Accessibility, safety and user control

Treat accessibility as **scope-aware functional quality**, not a decorative checkbox.

- Provide meaningful labels/names for interactive controls, including icon-only buttons.
- Make required actions keyboard operable when keyboard is a supported input mode; keep visible focus indication.
- Provide feedback that is not distinguishable solely by color where a status affects ability to play or understand the result.
- Offer user control over relevant audio, motion, flashing or camera sensitivity settings when requested or when the experience depends on them; honor any promised accessibility requirement.
- Prefer semantic DOM UI where its accessibility improves function; Canvas/WebGL-only UI requires equivalent alternative interaction when that is a project requirement.
- Avoid misleading controls, impossible-to-dismiss overlays, accidental purchases or irreversible changes caused only by a visual effect.
- If a requirement cannot be satisfied on the target implementation, report `PARTIAL`/`BLOCKED` and the exact limitation; don't assert accessibility certification from code inspection alone.

## 8. Time, seek, replay and lifecycle handshake

UI must obey selected **Time Contract** and **Lifecycle Handshake**:

1. During film `setTime(t)`, reconstruct the correct title/subtitle/overlay state from the approved timeline without re-firing irreversible effects.
2. For live gameplay, derive HUD from committed simulation/game state. A UI render frame cannot advance score or physics.
3. For recorded replay, render the accepted recorded state/timeline and use explicit policy for replaying UI transitions and sounds.
4. On `pause`, `reset`, scene switch or disposal, release UI-owned subscriptions, pending timers, pointer capture and transient actions as applicable.
5. Do not cancel, pause or dispose other domains' resources from the UI without explicit ownership/command authority.
6. Block **late async callbacks** from reattaching old overlays or overwriting a newly activated scene: use existing scene identity/generation guard, cancellation or equivalent checked mechanism.
7. Prevent duplicated event listeners and repeated effects after scene reentry; reset does not automatically mean destroy/recreate.
8. Preserve renderer/compositor ownership. Multiple overlays or canvases require an explicit compositing and capture policy.

## 9. UI / audio / camera / VFX interaction boundaries

| Event / interaction | UI response | Other authority |
|---|---|---|
| Player scores | Show new committed score and optional animation | Rules own score; audio/VFX may play cue |
| Player presses mute | Reflect actual mixer setting | Audio owner commits volume/mute |
| Player selects camera view | Show selected/available view | Camera owner performs transition |
| Water impact | Display status only if brief requires | Physics owns impact; water/VFX/audio consume confirmed fact |
| Film question/reveal | Show approved educational caption at exact shot time | Story Bible/math and timeline own truth |
| Inventory pickup attempt | Show requested/pending/committed state | Rules/contact determine actual pickup |

Use unique event identity/epoch as defined in Shared Control & Event when available. Do not register a second listener as an accidental alternative dispatcher.

## 10. Failure classification

| Class | Inspect first | Wrong shortcut |
|---|---|---|
| `UI_STALE_STATE` | Snapshot binding, event order, stale scene | Force gameplay state to match HUD |
| `UI_DUPLICATE_ACTION` | Input repeat, listener count, command identity | Ignore all inputs |
| `UI_FOCUS_LOSS` | Focus/held state, pointer cancel | Change physics movement speed |
| `UI_LAYOUT_CLIPPING` | Viewport/ratio, transform, safe zone | Shrink canonical character |
| `UI_WORLD_PROJECTION_ERROR` | Camera matrices, frame timing, bounds | Hardcode screen coordinates for all shots |
| `UI_CAPTURE_LEAK` | Preview vs export layer flags/capture root | Modify film story to hide menu |
| `UI_ASYNC_STALE_CALLBACK` | Scene generation, abort policy, disposed owner | Disable scene switching |
| `UI_RESOURCE_LEAK` | Event listeners, DOM detach, timers/subscriptions | Rewrite renderer |
| `UI_ACCESSIBILITY_GAP` | Actual supported input modes, labels, contrast and interaction | Claim compliance from source comments |
| `UI_FEEDBACK_MISMATCH` | Rules/clock/audio authoritative state | Animate success before commit |

Identify first reproducible failure, inspect narrow source path, patch smallest responsible owner, validate touched behavior and STOP. No renderer rebuild because a button is wrong.

## 11. Acceptance gates — U0 to U10

Run only **applicable** gates; `NOT_APPLICABLE` requires a justified reason. `PASS` requires observable evidence on the **tested artifact**.

| Gate | PASS evidence |
|---|---|
| **U0 — Source and scope** | Target mode/brief/required UI and actual source ownership documented; tested and delivered build identities known |
| **U1 — UI truth** | UI state correctly reflects committed rules/clock/audio/etc., including direct scene entry or state restore |
| **U2 — Command handling** | Required controls issue one valid intent; acceptance/rejection/pending are not falsely presented as successful completion |
| **U3 — Device interaction** | Required keyboard/mouse/touch/controller behavior verified, including press/release and focus/pointer cancellation when applicable |
| **U4 — Layout/readability** | Critical viewport/aspect ratio samples show no hidden controls, clipped text or unintended obstruction of subjects |
| **U5 — Camera/world anchoring** | World-space labels/targets remain aligned with actual camera and object bounds when used |
| **U6 — Visual identity** | UI follows approved visual style, preserves canonical assets/materials and intended clean output |
| **U7 — Audio/effects boundary** | UI controls correctly reflect settings and responses; no UI rerender creates duplicate SFX or irreversible events |
| **U8 — Time/replay** | Pause, reset, direct seek and replay follow declared mode; no stale caption or duplicated outcome |
| **U9 — Lifecycle/resource** | Scene reentry, disposal, async cancellation and listener/timer cleanup verified for changed UI paths |
| **U10 — Actual user experience** | Browser/target device interactions and representative frames inspected; required accessibility behavior tested in scope; no unverified universal certification |

For film with no approved UI: `U0` documents **clean-output requirement**, and relevant visual capture checks verify absence of production-inappropriate controls; interactive-only gates are `NOT_APPLICABLE`. Do not penalize film for intentionally having no gameplay HUD.

Validation tiers: static source/hash → logic/state binding → targeted browser interaction → visual inspection → representative flow. Do not repeat full engine certification for a documentation-only change or UI-only patch.

## 12. Bounded example acceptance scenarios

**Game:** Launch menu → start → player acts → HUD displays committed result → pause → resume → focus loss → restart → no stale state/listeners; run on the required viewport and input device.

**Film:** Open approved film → seek title/teaching/reveal/end timecodes → correct approved text only → clean render/capture → reset → same text/visibility; no debug HUD.

**Character preview:** Orbit/inspection and supported action controls operate existing character API; front/side/three-quarter states readable; no character rebuild.

**Interactive simulation:** Change a declared parameter → domain accepts → simulation responds on appropriate tick → UI reflects committed value → reset clears transients without a double simulation loop.

These are test *templates*, not automatically executed or sufficient for every project. Choose minimal scenarios for features actually used.

## 13. Report format and stop condition

```text
TSA UI HANDLING REPORT
Project / UI mode:
Approved UI elements and excluded overlays:
Actual source and served URL / content hash:
Active companion IDs + actual content hashes / adoption status:
REUSE | EXTEND | BUILD + inspected paths:
Authoritative state owners and UI command targets:
Required devices / viewport / visual style:
Time mode / pause-reset-replay policy:
Declared acceptance thresholds (if quantitative):
U0–U10: PASS | PARTIAL | FAIL | BLOCKED | NOT_TESTED | NOT_APPLICABLE
Screenshots and browser interaction evidence:
First failing behavior and responsible owner:
Files changed / delivered hash:
Remaining limitations:
STOP: REACHED | BLOCKED
```

**Finish when:** required UI and mode-specific exclusions are implemented, relevant gates actually pass for delivered artifact, critical bugs are absent, hashes/limitations are recorded. Otherwise report precise `FAIL`/`BLOCKED`. Do not add speculative components or expand unrelated test matrices.

## 14. Conflict, provenance and adoption

1. User's latest explicit approval and current project brief/Story Bible determine **what UI exists**. Existing source assets remain authoritative for canonical identity. Film/Gameplay specialists own their respective story/game truths.
2. Core Handling candidates own command/event, time and lifecycle **only if selected/adopted**; this draft only consumes those boundaries.
3. `Gameplay Runtime Quality Gate` remains final gameplay acceptance owner. Film's own execution/visual quality contracts remain final film acceptance owners. U0–U10 are **domain-level UI evidence**, not a second overall production certification.
4. PDF UI/game examples are references; never apply their specific hotkeys, HUD design or rendering stack as universal requirements.
5. A **filename or version number alone cannot establish which document is current**. Compare actual content hash, semantic diff, provenance, project references and user approval; updated content may retain an old version header.
6. Before adoption, run a bounded cross-contract review and one real UI scenario for game and/or film in scope, label each gate honestly, record explicit decision. No repo change or certification is implied by writing this candidate.

**End of proposed contract — existing TSA repository, canonical assets and accepted contracts remain untouched.**
