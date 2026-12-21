---
name: execution
description: Execute approved story bibles, film breakdowns, games, interactive simulations, and production runtime integration, including action cues, timing, lifecycle, gameplay, camera, audio, subtitles, materials, VFX, and validation while preserving canonical assets and selected scene engines.
---

# Execution

Guide downstream production behavior and delivery from approved inputs. Preserve canonical characters, existing runtime interfaces, scene authority and user's explicit camera, layout, duration, audio and output requirements. This skill provides contracts and routing, not a standalone runtime, renderer, or automatic film generator.

Use the relevant production domain; do not apply every bundled contract. Contract activation follows declared scope and actual project adoption. A PROPOSED / NOT ADOPTED file remains proposed unless explicitly selected for a scoped trial or approved adoption. Historical evidence is not active authority; no status promotion on discovery or invocation.

## Select relevant sources

- For pre-production or breakdown only, read [Master Film Breakdown](motionnadfilem/TSA_MASTER_FILM_BREAKDOWN_v1.0.0.md). Do not start production if the requested deliverable is a planning document.
- For approved Story Bible execution, read [Story Bible to Production](motionnadfilem/TSA_STORY_BIBLE_TO_PRODUCTION_EXECUTION_CONTRACT_v1.1.0.md). For HTML films use [Master Film Execution](motionnadfilem/TSA_MASTER_FILM_EXECUTION_v2.0.0.md) and [HTML runtime reference](reuse/TSA_HTML_FILM_RUNTIME_CONTRACT_v1.0.md) as applicable. For a selected non-HTML engine, reuse compatible production semantics only; do not force HTML/Three.js or silently change delivery format.
- For character integration read [Motion authority](../buildcharacter/MOTION_AUTHORITY.md), [Universal Motion](motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md) and [Spatial](../buildcharacter/04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md). Use actual canonical geometry, rig, action APIs and contact provider; delegate character changes to [buildcharacter](../buildcharacter/SKILL.md) when authorized.
- For control/lifecycle integration see the proposed [events](corehandling/01_SHARED_CONTROL_EVENT_CONTRACT.md), [time/simulation/replay](corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md) and [lifecycle handshake](corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md). Apply only selected/adopted portions.
- For gameplay/simulation see proposed [gameplay](gameplayexecution/01_GAMEPLAY_EXECUTION_CONTRACT.md), [input/AI/physics](gameplayexecution/02_INPUT_AI_PHYSICS_HANDLING.md), and [runtime quality](gameplayexecution/03_GAMEPLAY_RUNTIME_QUALITY_GATE.md). Live simulation state is not a fixed film timeline.
- For relevant presentation see proposed [UI feedback](presentationhandling/01_UI_INTERACTION_FEEDBACK_CONTRACT.md), [audio/SFX/music](presentationhandling/02_AUDIO_SFX_MUSIC_HANDLING_CONTRACT.md), [interactive/cinematic camera](presentationhandling/03_CAMERA_INTERACTIVE_CINEMATIC_HANDLING.md), [materials/VFX/environment](presentationhandling/04_MATERIAL_VFX_ENVIRONMENT_EFFECTS.md), and [film visual quality](motionnadfilem/TSA_FILM_VISUAL_%26_CINEMATIC_QUALITY_BR.md). Do not add unrequested HUD, automatic camera lock, voice generation, audio or effects.
- For math-film or named character regressions read [reuse authority](reuse/REUSE_AUTHORITY.md). The NB v3.1.0 proposal requires explicit adoption and verified integration; do not universalize project-specific gates.
- Historical audits in the package provide provenance only; do not load them by default as instructions for production.

## Compose with external scene/visual skills

If the project explicitly selects or provides TSAVSkill scene-production, use that capability for scene implementation and compatible engine routing. If VIDSOFT or another external visual engine is selected, leave visual identity, environment/optics and rendering to its demonstrated provider roles. Execution owns action/cue behavior and domain integration; it does not independently establish a competing scene, renderer, camera controller or animation clock. Coordinate one agreed owner for each shared runtime role. If a required engine or adapter is missing, report BLOCKED. A provider name or skill document is not interoperability evidence.

## Workflow

1. Identify the approved Story Bible/brief, breakdown/cast/cues, canonical assets, requested format and acceptance criteria; resolve conflicting source revisions. Inspect only the relevant dependency cone.
2. Record REUSE, EXTEND or BUILD with evidence. Map actual engine bindings, adoption status and ownership of timeline, camera, lifecycle, character motion, environment/contact, gameplay, audio and display. Do not overwrite source contracts.
3. Implement the approved scene/action sequence using compatible native interfaces. Keep subtitle/audio cues synchronized to authoritative time; respect requested interactivity and user-controlled camera. Do not invent dialogue, generate VO against instructions, or substitute fixed animation for live simulation.
4. Review imports/dependencies, scope, initialization, timeline boundaries, ground/contact and path/actor footprint, reset/seek/playback lifecycle and resource ownership. Do not silently clamp failed ground queries or replace missing assets.
5. Validate applicable source/build, runtime, visual, motion and delivery gates independently. For browser work observe load and requested controls/errors; for video verify decoded frame continuity and requested format/timing; for interactive work verify actual gameplay and lifecycle. A static checker is not runtime evidence.
6. Report exact artifacts and run instructions, code-review findings, actual tests, statuses PASS/FAIL/BLOCKED/NOT_TESTED, and limitations. Stop after the requested scope.

Install both EXVIDSkill sibling packages together so shared contracts resolve. Use actual project-local skill discovery or explicit local source paths; do not claim native discovery merely because SKILL.md exists.
