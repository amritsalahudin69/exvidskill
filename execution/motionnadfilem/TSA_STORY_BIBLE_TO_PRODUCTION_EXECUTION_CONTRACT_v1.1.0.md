# TSA — STORY BIBLE TO PRODUCTION EXECUTION CONTRACT

**Contract ID:** `TSA-STORY-BIBLE-TO-PRODUCTION-EXECUTION`  
**Version:** `1.1.0`  
**Status:** Production baseline with EP02 evidence-led amendments  
**Derived from:** User-reported successful execution approach of Numberblocks Episode 01 — *The Great Musical Chair Challenge*  
**Historical primary source (external; not bundled):** `NUMBERBLOCKS_EP01_STORY_BIBLE.md` — provenance only; obtain the approved primary input for any new production.

## 0. PURPOSE

Turn an approved Story Bible into a directly executable production plan without unnecessary engineering work, repeated technical investigations, or open-ended validation loops.

The Story Bible is the source of truth for story, learning objective, runtime, sequence timing, characters, assets, environment, actions, camera, sound, voice/text policy, output, and acceptance criteria.

The agent executes that specification. It does not restart the design process or turn every known requirement into a new research project.

This contract records the production approach the user reports as successful in Episode 01. It does not certify every future project or asset.

## 1. CORE PRINCIPLE

**Understand once, specify clearly, execute directly, validate only what can fail in the current implementation, then stop.**

The agent MUST:
1. Read the approved Story Bible and explicitly named companion contracts/skills.
2. Identify actual source assets and output destination.
3. Translate the Story Bible into the required scene/shot implementation.
4. Reuse existing characters, environments, and runtime capabilities.
5. Implement the result with the smallest practical change set.
6. Perform bounded smoke checks on the delivered result.
7. Report changed files, outcome, and concrete blockers.

The agent MUST NOT:
- Reopen settled creative decisions without a concrete contradiction.
- Repeat technical explanations or proof exercises already established by governing contracts and unchanged source implementation.
- Invent architecture, frameworks, controllers, tools, or documents when existing capabilities suffice.
- Run broad repository audits unrelated to the requested production.
- Add validation stages that do not affect the deliverable.
- Claim success without checking the actual output.

## 2. SOURCE-OF-TRUTH ORDER

Resolve conflicts in this order:
1. Explicit user instructions for the current episode.
2. Approved episode Story Bible.
3. Explicitly selected production skill and visual-style skill.
4. Active TSA master and specialized contracts.
5. Existing canonical character/environment assets and runtime interfaces.
6. Agent assumptions (lowest authority).

The Story Bible locks creative intent and episode-specific choices. TSA contracts govern how those choices are built. A visual-style skill governs style execution; it does not rewrite the story or asset requirements.

If authoritative sources conflict, report the exact conflict. Do not silently choose one.

## 3. INPUT AND ASSET MAPPING

Read the user-provided values for repository root, production skill, visual-style skill, project directory, Story Bible, character directories, environment path, output directory, and requested local server command.

Do not infer paths from old episodes or example archives.

Inspect only the named asset directories and files needed by the Story Bible. Identify real canonical character paths. Preserve geometry, proportions, face, materials, and identity. Do not recreate or substitute a character merely because another implementation is easier.

Use the named environment as authoritative. Do not generate a replacement environment when one is supplied. Create only episode-specific props required by the Story Bible; match the existing environment's scale, ground, lighting, and style.

If a required asset is genuinely missing or cannot load, report its exact path and consequence. Do not silently substitute.

## 4. SKILL USE

Use the selected skills for distinct purposes:
- **Production skill** (for example `/scene-production`): production workflow, scene construction, Three.js/HTML implementation, assembly, and runtime delivery.
- **Visual-style skill** (for example `/vidbrick`): visual treatment, materials, lighting, rendering language, and style consistency.

Do not conflate a style skill with a production capability. Do not claim a skill was invoked if it was unavailable or not actually used. If a requested skill is inaccessible, report that limitation and follow accessible contract instructions without pretending the skill ran.

## 5. STORY BIBLE AS EXECUTION SPECIFICATION

A usable Story Bible provides:
- logline, premise, theme, and learning objective;
- exact runtime and sequence/scene timecodes;
- character list and canonical asset locations;
- environment path and reuse rules;
- scene actions and outcomes;
- camera framing/movement;
- character motion requirements;
- sound and text/voice policy;
- production output path;
- acceptance criteria and stop condition.

Preserve approved story and timing. Small implementation decisions may be made when needed to realize a shot, but do not change story, arithmetic, character roles, outcome, runtime, or visual constraints without authorization.

If a minor detail is unspecified, choose the simplest coherent cinematic solution consistent with the Story Bible. Ask the user only when a missing decision materially changes story, canonical identity, asset choice, or production result.

## 6. EXECUTION-FIRST IMPLEMENTATION

After source mapping, proceed directly:
1. Prepare episode entry point and scene timeline.
2. Load the named environment.
3. Load canonical characters.
4. Add only required props.
5. Stage characters and props in the usable environment.
6. Implement scene actions and character motion.
7. Implement camera cuts/moves and timing.
8. Add music/SFX/text only as specified.
9. Remove development-only UI from production view.
10. Run bounded smoke checks and capture concise evidence.

Do not create a separate prototype or pilot if the requested deliverable can be implemented directly using existing runtime and assets.

Do not build a new shared engine during an episode task merely because a local asset lacks an action function. Use the established engine/adapter architecture where present. If a genuinely missing capability blocks a required shot, identify and implement only the smallest responsible change, subject to the applicable motion contract.

## 7. MOTION AND CINEMATIC READABILITY

Motion must serve the action and remain readable at the final camera distance. Implement body-plan-appropriate actions required by the Story Bible, such as walk/run/sprint, acceleration/deceleration, turns, sidesteps/dodges, jump/fall/landing, braking, sitting, pushing/pulling, and recovery.

Do not substitute:
- root translation for articulated locomotion;
- continuous bobbing for a run cycle;
- arbitrary playback-rate increases for coherent acceleration;
- camera shake for action energy;
- repeated idle loops for purposeful performance.

Use actual rig controls. Preserve canonical identity. Coordinate contact with the named environment and active spatial contract.

The agent does not need to re-prove universal motion architecture for each episode. Check that required actions are available for selected characters and inspect resulting shots. If implementation and dependencies are unchanged and prior evidence applies, do not repeat unrelated engine certification.

## 8. ENVIRONMENT AND SPATIAL REUSE

The supplied environment is the authoritative set.

The agent MUST:
- load the exact environment path;
- respect its coordinate system, ground, bounds, and available surface provider;
- stage characters and props within the usable area;
- preserve environment source unless a concrete integration defect requires a minimal patch;
- avoid duplicating or rebuilding existing scenery.

The agent MUST NOT generate a replacement environment, guess ground height when usable surface data exists, scale characters to hide placement errors, place props outside the usable area, or add debug contact markers to the final image.

Investigate environment internals only as far as needed for this episode. Do not repeat full environment research when the required interface is known and unchanged.

## 9. CAMERA, EDITING, AND CLEAN PRESENTATION

Camera choices must make the story understandable and action visible. Follow Story Bible shot intentions. Maintain readable character size, visible spatial references during movement, screen-direction continuity, clear wide shots for counting/grouping, and motivated camera movement/cuts.

Unless explicitly requested, production output contains no debug cards, status panels, FPS counters, control buttons, asset labels, axes, grids, bounding boxes, contact markers, developer HUD, or browser-like overlays.

Developer diagnostics may remain behind a development-only flag but must be absent from the production presentation by default.

## 10. VOICE, MUSIC, AND TEXT

Follow the Story Bible exactly. If it says no VO, do not generate narration. If it says no dialogue, do not add character dialogue. Do not invent voice cloning or speech-generation capabilities.

Music and sound effects support action and editorial rhythm. On-screen arithmetic/text appears only at story beats where it aids comprehension. Do not turn cinematic typography into a permanent HUD.

## 11. BOUNDED VALIDATION — NO OVER-ENGINEERING

Required checks:
1. **Load:** actual episode entry point opens; required imports/assets resolve; no blank render.
2. **Timeline:** total runtime and scene boundaries match Story Bible.
3. **Story:** key actions and arithmetic/outcome are present and understandable.
4. **Motion:** required actions visibly read as intended; no obvious root-only sliding or broken transitions.
5. **Spatial:** characters/props are on intended surfaces; no obvious floating, sinking, or major clipping.
6. **Camera/visual:** characters are framed and readable; production view has no debug UI.
7. **Smoke test:** inspect opening, major action beats, transitions, and ending. Seek/scrub only where supported and relevant.

Do not rerun universal engine certification for every episode when engine/dependencies have not changed. Do not repeat full character conformance for unchanged canonical characters where applicable evidence already exists. Do not repeat full environment certification when the same environment/provider is unchanged and already accepted. Do not run unrelated performance, browser, or cross-platform matrices.

Prior evidence may be reused only when it identifies the same source/version/dependency and the current task has not changed the relevant implementation. If source/version changed or the current shot exposes a defect, perform the smallest targeted check.

Evidence statuses:
- `PASS` — directly checked and successful.
- `PARTIAL` — some required portions checked, others not.
- `FAIL` — a checked requirement failed.
- `BLOCKED` — a specific missing dependency/decision prevents progress.
- `NOT_TESTED` — not executed.

A contract statement is not runtime evidence.

## 12. STOP CONDITION

The episode task is finished when:
1. approved Story Bible is implemented;
2. required scenes/timecodes are represented;
3. actual named assets and environment are used;
4. required actions and story beats are readable;
5. final presentation is clean;
6. bounded smoke checks pass, or remaining blocker is precisely documented;
7. changed files and output locations are reported.

Stop then. Do not continue into unrelated engine redesign, asset refactoring, broad repository audit, extra proof projects, or speculative optimization.

If an asset/capability is missing, stop only the affected scope and report exact file/interface/action, blocked scene/shot, smallest viable remedy, and whether approval is required.

No open-ended validation loop. No extra validation merely to make the report look more rigorous.

## 13. REQUIRED EXECUTION REPORT

```text
STATUS: PASS | PARTIAL | FAIL | BLOCKED

PROJECT:
STORY BIBLE:
OUTPUT:
CHARACTERS USED:
ENVIRONMENT USED:

IMPLEMENTED:
- scenes / timeline
- character actions
- camera / sound / text

VALIDATION:
- load:
- timeline:
- story:
- motion:
- spatial:
- clean presentation:

CHANGED FILES:
BLOCKERS / LIMITATIONS:
STOP CONDITION:
```

Keep reports concise. Do not narrate internal reasoning or produce long progress reports. Report concrete work, evidence, and remaining blockers.

## 14. EPISODE 01 PRODUCTION PATTERN

The following pattern is retained from Episode 01 and reused when relevant, not copied blindly:
- clear creative north star and learning takeaway;
- reference analysis separating what to adapt from what not to copy;
- explicit story rules and character-role plan;
- reuse of canonical characters;
- reuse of existing environment with only story-required props;
- exact runtime divided into timed sequences;
- each scene specifies purpose, action, camera, motion, sound/arithmetic cue, and end frame;
- motion energy follows story rhythm: energetic action, short readable thinking beat, renewed action, stable ending;
- voice/dialogue policy explicitly stated;
- clean cinematic output without HUD/debug panels;
- compact acceptance gates and concrete stop condition.

Episode 01's musical-chair plot, five characters, four/five chairs, equations, and 180-second timing are episode-specific, not universal requirements.

## 14A. EDUCATIONAL PACING AND ARITHMETIC DENSITY (v1.1.0)

**Goal:** preserve comprehension and story action; operation count is not a quality metric.

- Before locking an episode Story Bible, choose a **teachable-moment budget** based on age, complexity, action, narration pace, and episode duration. Do not mechanically increase arithmetic count to fill time.
- **For Numberblocks EP02 (240 seconds), the editorial target is 12–16 principal arithmetic moments, preferably 14**, subject to approval in the revised EP02 Story Bible. This is an episode-specific recommendation, **not** a universal quota for all 4-minute films.
- Count a *principal moment* as one clearly staged instructional event that viewers can see and understand. A connected merge, split, explanation, or related equation may belong to one continuous moment rather than counting every on-screen formula as a new event.
- Allow time for **setup → character action → mathematical reveal → reaction/comprehension**. Spend additional time on physically complex transformations and giant characters; use shorter moments for simple visual reinforcement.
- Arithmetic typography and narration must match the actual active objects and outcome. Suppress redundant equations that crowd the scene. Do not allow math pacing to erase character performance.
- **Change control:** if an already-approved Story Bible specifies a conflicting number (e.g., the current EP02 bible's 48 events), do not silently overwrite the bible or drop events in code. Obtain the user's episode-level revision decision and update only that Story Bible and its production timeline together.

## 14B. INTER-CHARACTER CLEARANCE AND TRANSFORMATION SPACE (v1.1.0)

**Goal:** characters remain visually solid and distinct without introducing a new physics engine.

- In addition to ground contact, derive a simple **horizontal footprint** from each character's renderer-native bounds at actual displayed scale. Use it for per-shot placement and approach distances, especially for giant characters.
- Stage and animate ordinary movement so **unrelated character body volumes do not visibly intersect**. Check paths and endpoints, not just starting positions. Preserve reachable walkable surfaces and camera visibility.
- For intentional merge/split, allow intersection **only in the scripted transformation window**, with a readable approach, contact/assembly or separation, and exit. Outside that window restore clearance; no silent teleport/duplication.
- Prefer deterministic shot-specific spacing, trajectory adjustment, and staging over broad collision libraries, rigid-body simulation, or invasive changes to canonical assets. Where full continuous collision is unnecessary, use simple bounded overlap checks at meaningful motion samples.
- Smoke check at least one crowded small-character shot, one moving interaction, and a giant merge/split shot. If major clipping is seen, patch the affected staging only.

## 14C. CANONICAL NUMERIC IDENTITY VISIBILITY (v1.1.0)

**Goal:** the number integrated into a Numberblock's body is always readable when the character is the subject.

- Preserve the **existing canonical numeric glyph/numberling mesh or texture**, its proper value, color, material, position, and relation to its character body during clone/conversion and animation.
- **Do not treat the numeral as optional merely because one guessed node name is missing.** Resolve the actual canonical numeric representation for each selected asset (named node, mesh, texture, or material) with targeted inspection. Fail clearly when an essential numeral is absent or invisible; never fake PASS from `root`/`metadata` readiness alone.
- Preserve numeral material/texture content through renderer-version conversion, including canvas-backed textures and transparency as applicable. Keep the number oriented toward the active camera **where the canonical character design requires it**, without breaking head/body hierarchy.
- Do not substitute permanent floating labels, developer IDs, HUD badges, or generic overlays for a missing body numeral. Temporary diagnostics are development-only.
- **Acceptance evidence:** inspect opening, representative small/mid/giant characters, an articulated turn, and a merge/split result. The visible body numeral must agree with character identity and the arithmetic reveal.

## 14D. EP01 BASELINE REUSE / EP02 REVISION ORDER (v1.1.0)

- Use the verified **EP01 integration pattern** as the first reference for environment, canonical assets, renderer compatibility, motion adapter, camera, and playback; do **not** blindly copy its plot or assume its limited asset set proves every large asset works.
- Once runtime is PASS, improve the film by **targeted content and visual corrections**, not a full rebuild. For EP02, resolve priorities in this order: (1) approved arithmetic pacing adjustment and corresponding VO, (2) canonical numeral visibility, (3) shot-specific clearance and transformation staging, (4) bounded visual smoke test, then STOP.
- Do not introduce multiple new contracts, archive documents, broad test matrices, or new infrastructure for these concerns. Keep the contract and narrative bible as the governing documents.

## 15. CHANGE CONTROL

This contract governs Story Bible-to-production workflow. It does not replace film execution/breakdown masters, video reference breakdown contract, visual-style skills, character motion contract, spatial/ground-contact contract, or 3D asset conversion contracts.

When those sources define a technical requirement, follow them. This contract prevents redundant re-investigation; it does not weaken their requirements or authorize unsupported claims.

Version changes must be additive and evidence-led. Version 1.1.0 adds reusable pacing, spatial-clearance, and canonical-numeral visibility requirements based on the EP02 review; its recommended 12–16 arithmetic moments are **specific to EP02**, not a mandatory universal target. Do not revise this contract merely to accommodate one isolated episode-specific choice.
