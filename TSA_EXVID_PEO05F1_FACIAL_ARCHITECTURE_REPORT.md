# TSA — EXVID-PEO-05F.1 Facial Architecture & Knowledge Extraction

## Status

**Architecture proposal only — NOT IMPLEMENTED / NOT ADOPTED.** This review inspected the seven user-provided HTML references and relevant EXVIDSkill contracts and candidate code. No runtime, scene, or audio-to-viseme integration was performed. The HTML references and existing contracts were not modified.

## 1. Source audit and evidence

The source set is `faceexpretion/08_*_6contract_v3.html` through `14_*_6contract_v3.html`.

| Area | Actual evidence | Limits |
|---|---|---|
| Face hierarchy | The 08–13 examples parent a `faceGroup` under `headPivot` and create grouped eyes and mouth geometry; see `08_girl_brookhaven_preppy_6contract_v3.html:491-524`. 14 uses the same broad hierarchy at `14_boy_obby_adventurer_6contract_v3.html:453-500`. | Three.js scene-graph groups and primitive geometry are demonstrated, not a reusable skeletal facial rig, blendshape set, or engine-neutral control schema. |
| Eyes | 08–13 build eye whites and pupils (`08_girl_brookhaven_preppy_6contract_v3.html:494-501`); the same normalized `buildEye` function body occurs in all six files. 14 adds iris and glint geometry and a brow pivot (`14_boy_obby_adventurer_6contract_v3.html:456-481`). | 08–13 do not expose iris or eyebrow controls in that builder. In 13, sunglasses are also part of the character presentation and may occlude eye readability. |
| Mouth and jaw | 08–13 create a mouth group, smile-line torus, and optional open-mouth circle (`08_girl_brookhaven_preppy_6contract_v3.html:510-524`). 14 uses a smirk-line and open-mouth circle (`14_boy_obby_adventurer_6contract_v3.html:489-504`). Expressions toggle visibility and scale those shapes. | No jaw joint/control or speech-specific mouth pose is present in these references. |
| Presets | 08–13 expose `cool_smile`, `happy`, `focused`, `surprised`, and `panicked` (`08_girl_brookhaven_preppy_6contract_v3.html:77-81`; `13_boy_cozy_pajamas_sunglasses_6contract_v3.html:74-78`). 14 uses `adventurous` in place of `cool_smile` (`14_boy_obby_adventurer_6contract_v3.html:74-78`). The normalized `applyExpression` body matches across 08–12; 13 and 14 have character-specific variants. | These are discrete per-character presets, not a shared semantic expression library or parameterized facial capability manifest. Preserve existing IDs; do not silently equate `cool_smile` and `adventurous`. |
| Blink and gaze | `applyExpression(expr, t)` applies a periodic sine-threshold blink by scaling the eye groups (`08_girl_brookhaven_preppy_6contract_v3.html:602-608`, `14_boy_obby_adventurer_6contract_v3.html:600-604`). The `panicked` preset also moves pupils/iris horizontally using a time-based oscillation (`08_girl_brookhaven_preppy_6contract_v3.html:629-636`, `14_boy_obby_adventurer_6contract_v3.html:634-650`). | Blink is coupled to expression evaluation, not an independent blink channel. Panic jitter is not target-directed gaze, gaze intent, or a gaze-following interface. |
| Controller and time | The examples switch preset IDs through UI buttons and call the expression controller from a local animation loop. For example, 08 has `clockTime`/seek handling at `08_girl_brookhaven_preppy_6contract_v3.html:600,860-875`, then `performance.now()` and `requestAnimationFrame` at `08_girl_brookhaven_preppy_6contract_v3.html:892-903`; 14 does so at `14_boy_obby_adventurer_6contract_v3.html:597,875-890,908-921`. | This is a reference-page clock/loop, not the proposed shared caller-time interface. Do not copy its independent loop into EXVIDSkill. |
| Speech | Targeted searches of all seven HTML files found no `viseme`, `phoneme`, or lip-sync mapping/controller. | There is no evidence of speech articulation, audio alignment, or production lip-sync. |

The repeated code is useful prior art for local face grouping, baseline reset, and discrete pose switching. The references do not establish reusable production capability or cross-runtime conformance.

## 2. Existing EXVIDSkill baseline and gaps

- `buildcharacter/MOTION_AUTHORITY.md:16-23` assigns canonical geometry, identity, body plan, rig, neutral transforms, and adapter capabilities to the character/Build Character layer. The character adapter maps semantic actions to local rig controls; scene-production owns scene implementation and renderer/camera/runtime coordination when separately provided.
- Universal Motion v1.1.0 mentions optional “head/face response” as secondary motion (`execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md:134`). It does not define facial channels, expression semantics, visemes, or a facial profile. This is not evidence of a facial evaluator.
- The current development registry schema lists rig controls and action capability records (`development/exvidskill_registry_candidate/exvidskill_registry/profiles.py:39-80`). It has no facial profile, expression mapping, blink, gaze, or viseme fields; targeted search of the candidate package found no facial-specific implementation.
- The PEO-05 adapter accepts caller-supplied time and evaluates local rig transforms, but its reference implementation evaluates only the `walk` action (`development/exvidskill_registry_candidate/exvidskill_registry/adapter.py:61-89, 196-256`; `action_definitions.py:35-88`; `TSA_EXVID_PEO05_MOTION_REPORT.md:5-15`). No facial evaluation was tested.
- The Humanoid Articulation Profile v1.2 remains conditional on compatible humanoid topology and explicit project selection (`buildcharacter/MOTION_AUTHORITY.md:6-8, 27-34`). A facial profile must be optional and body-plan-independent; it must not make humanoid anatomy mandatory.
- Relevant lifecycle/time drafts remain `PROPOSED / NOT ADOPTED` (`execution/corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md:5`; `TSA_EXVID_PEO02_ARCHITECTURE_PROPOSAL.md:77, 108`). This proposal does not adopt them or change any contract status.

Current capability classification: **HTML facial presets and local geometry — demonstrated in references only; registry facial declaration — missing; facial adapter/evaluation — missing; visual/runtime/speech conformance — NOT_TESTED.**

## 3. Proposed renderer-independent data model

Add an optional, versioned `FacialCapabilityProfile` referenced from the existing character/capability record. It is a design proposal, not an implemented schema.

Minimum fields:

- Identity binding: `characterId`, `assetRevision`, `assetSourceSha256`, `rigProfileHash`; include a separate facial-source reference/hash only when facial geometry or rig is independently sourced.
- Profile metadata: `recordSchemaVersion`, `profileVersion`, `adapterCompatibility`, and content hash.
- Per-channel status: `SUPPORTED`, `UNSUPPORTED`, or `NOT_APPLICABLE` for body motion, emotion, blink, gaze, and speech viseme. Face capability is optional; absent facial controls must not disable body motion.
- `controls`: semantic control ID, character-specific target/mapping, neutral value, local transform/channel, units, and allowed range. A profile can map zero or more semantic controls; no anatomical controls are assumed.
- `expressionMappings`: semantic expression ID to weighted local control deltas, with intensity/range and optional transition metadata.
- `visemeMappings`: viseme ID to local pose/control mapping, separately from language-specific phoneme-to-viseme tables.
- `evidenceRefs`: evidence record/hash bound to the exact asset revision, rig/profile hash, capability hash, adapter/version, and tested channel. A file’s presence alone is not evidence.

Keep the shared semantic definitions separate from character-specific mappings. This allows one expression/viseme definition to be reused across compatible rigs while preserving each canonical face and its geometry. Declaration, structural control compatibility, headless evaluation, and runtime/visual verification are distinct statuses.

## 4. Expression library proposal

Target a versioned library of at least 24 semantic presets. These are proposed identifiers, not claims that the source HTML implements them.

| Category | Proposed semantic IDs |
|---|---|
| Positive | `joyful`, `delighted`, `content`, `relieved`, `grateful` |
| Negative | `sad`, `disappointed`, `frustrated`, `angry`, `afraid` |
| Reaction | `surprised`, `shocked`, `disgusted`, `amused` |
| Cognitive | `focused`, `curious`, `confused`, `skeptical`, `thinking` |
| Social | `friendly`, `confident`, `apologetic`, `empathetic`, `playful` |

Compatibility rule: retain current character-specific preset IDs as versioned aliases or legacy mappings. `focused` and `surprised` have direct semantic counterparts; mappings for `happy` and `panicked` require explicit reviewed equivalence. Keep `cool_smile` and `adventurous` distinct until their owners approve a mapping. Never overwrite an existing character mapping to make it resemble a generic expression.

An expression definition specifies semantic intent, permitted intensity, and optional transition behavior. It must not prescribe universal mesh proportions or assume brows, eyelids, lips, or a jaw exist.

## 5. Speech articulation proposal

Use the requested viseme IDs as a minimum semantic inventory:

| Viseme | Suggested phoneme class | Notes |
|---|---|---|
| `REST` | Silence/neutral | Character-specific neutral mouth; not inferred from missing audio. |
| `A` | /a/ | Open-vowel class; map only if the rig supports it. |
| `I` | /i/ | Front-vowel class. |
| `U` | /u/ | Rounded-vowel class. |
| `E` | /e/, /ɛ/ | Language-specific mapping; do not merge automatically with schwa. |
| `E_PEPET` | /ə/ | Preserve the distinction required for Indonesian “e pepet”; other languages may map differently. |
| `O` | /o/, /ɔ/ | Language-specific rounded-vowel class. |
| `MBP` | /m/, /b/, /p/ | Bilabial closure class; unsupported if required facial controls are absent. |
| `FV` | /f/, /v/ | Labiodental class; teeth/lip detail is rig-dependent. |
| `SZ` | /s/, /z/ | Sibilant class; do not assume visible teeth controls. |
| `TDLN` | /t/, /d/, /l/, /n/ | Broad tongue/alveolar class; mapping is character- and language-dependent. |

Keep language/phoneme-to-viseme mapping separate from the character pose mapping. Mark unsupported controls explicitly instead of approximating them silently. A caller may supply authored viseme cues and time; automatic audio-to-viseme alignment is out of scope. No current reference demonstrates any of these speech mappings.

## 6. Deterministic composition and authority

All channels use the same caller-supplied time as body motion. Evaluation must be a deterministic function of the bound profile, channel requests, parameters, and time; no facial clock, frame loop, timer, or hidden playback state is introduced.

Proposed composition:

1. Start from the adapter’s declared neutral local pose.
2. Apply a semantic emotion at bounded intensity and deterministic transition weight.
3. Apply a speech viseme to its declared mouth/jaw control mask. Where it overlaps emotion controls, speech owns those mouth controls for that evaluation; emotion remains on non-overlapping controls.
4. Apply blink only to declared eyelid controls. Blink must not be inferred from expression, viseme, or eye scaling when that would violate the character’s canonical face.
5. Apply gaze only to declared ocular controls, clamped to the profile’s ranges. Gaze direction/target intent comes from the caller; camera tracking and target selection stay with the external scene/runtime provider.

Profiles should prefer disjoint control masks. If mappings overlap, the profile must specify deterministic priority and blend behavior; unresolved conflicts are incompatible, not a silent “best effort.” Intensity/weights are bounded (proposed normalized range `0..1`), transitions use explicit caller-time intervals and a declared easing rule, and evaluation starts from neutral so seek/repeat/reset cannot accumulate transforms.

If a character has no facial profile or lacks a requested optional channel, report that channel as unsupported/not applicable while leaving body motion available. If the request makes that channel mandatory, return a bounded `BLOCKED`/incompatible result; do not synthesize facial geometry or fallback to another character’s rig.

| Owner | Responsibility | Boundary |
|---|---|---|
| Build Character | Canonical face identity/geometry, optional facial rig, neutral pose, profile declaration, control and range evidence | Does not own scene placement, camera, world trajectory, or a forced common face topology. |
| Execution | Selects approved semantic expression, blink/gaze/viseme cues and parameters; passes the authority time | Does not rebuild geometry, solve local facial rig transforms, create a second clock, or perform audio alignment. |
| Character adapter | Resolves profile compatibility and maps/evaluates channels into character-local controls | Does not own world placement, camera, environment, global clock, or renderer. |
| TSAVSkill `/scene-production` (when selected) | Scene implementation, runtime coordination, compatible engine binding | Must preserve canonical character and single-owner time/root-motion boundaries. |
| VIDSOFT `/vidsoft` (when selected) | Its declared visual identity, environment/optics, and rendering provider roles | Optional visual provider; does not replace character identity or execution authority. |
| Audio/phoneme provider (if later selected) | May supply authored or externally aligned cues under an approved interface | No automatic alignment is proposed here. |

These external roles are reported from EXVIDSkill’s declared integration boundary (`execution/SKILL.md:25`, `buildcharacter/MOTION_AUTHORITY.md:18-23`); TSAVSkill and VIDSOFT repositories were not inspected, and interoperability is **NOT_TESTED**.

## 7. Proposed PEO-06 integration and proof plan

After architecture review and explicit approval:

1. Add a facial profile reference to the existing registry without changing existing registry API behavior or canonical asset records.
2. Implement profile validation and resolution for character revision, asset/rig/profile hashes, adapter compatibility, supported channels, required controls, and parameter bounds.
3. Extend the adapter with optional facial-channel evaluation at caller time. Keep body-only binding and motion valid for characters without facial controls.
4. Use bounded synthetic fixtures for headless tests, then an approved real character/adapter for any production claim. Do not treat the HTML pages as runtime certification.
5. Validate declaration, structural compatibility, headless deterministic pose, visual readability, and speech/runtime integration separately.

Minimum acceptance evidence:

- Reuse one semantic expression on two compatible facial rigs with different mappings, without changing either canonical source.
- Verify numerical local-control changes, neutral reset, same-input determinism, seek/repeat behavior, channel composition, and explicit rejection of stale hashes/missing required controls.
- Verify a character with no facial rig still evaluates its body action and reports facial channels as unavailable.
- Verify viseme pose mappings only from authored cues; visual speech/lip-sync and audio alignment remain separate gates.
- Bind evidence to the tested asset revision, rig/profile, capability, adapter version, and artifacts. Do not promote a declaration or synthetic fixture to production conformance.

Real asset/adapter availability and a selected runtime are dependencies for production proof, not assumptions. Until those exist and are tested: headless facial evaluation, visual animation, external runtime interoperability, production conformance, and lip-sync are **NOT_TESTED**.

## 8. Decision and limits

The proposal preserves Universal Motion v1.1.0, keeps Humanoid Articulation Profile v1.2 conditional, and leaves all existing adoption statuses unchanged. It does not adopt proposed lifecycle contracts, add a renderer/scene orchestrator/global clock, or modify TSAVSkill/VIDSOFT.

**Changed files:** `TSA_EXVID_PEO05F1_FACIAL_ARCHITECTURE_REPORT.md` only.

**Final status:** **PASS — source audit and architecture proposal delivered; implementation intentionally NOT_STARTED pending architecture review.**
