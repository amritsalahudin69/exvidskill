# TSA FILM VISUAL & CINEMATIC QUALITY BREAKDOWN
**Version:** 1.0.0  
**Status:** AUDIT FINDINGS / PROPOSED PRODUCTION STANDARD  
**Scope:** Universal HTML / Three.js Film Production

## 1. PURPOSE

This document establishes mandatory visual and cinematic quality controls for all TSA film productions.

It supplements:

1. TSA_MASTER_FILM_EXECUTION
2. TSA_MASTER_FILM_BREAKDOWN
3. TSA_VIDEO_BREAKDOWN_MASTER_CHAT

Its purpose is to prevent technically functioning scenes from being accepted when their visual composition, character presentation, environment integration, cinematography, animation, or film continuity is inadequate.

A successful HTML build does not constitute a successful film.

## 2. CHARACTER-TO-WORLD SCALE CONTRACT

### 2.1 Canonical character preservation

- Preserve canonical character geometry.
- Preserve identity-defining proportions.
- Preserve materials, colors, costume and facial identity.
- Never redesign a canonical character to solve a scene composition problem.
- Root transformation and integration scale may be adapted with documentation.

### 2.2 World scale calibration

Before scene production:

1. Inspect character source dimensions.
2. Calculate character bounding boxes.
3. Inspect environment bounding boxes.
4. Establish the environment's ground plane.
5. Establish the character's floor-contact origin.
6. Define an explicit world-unit conversion.
7. Validate the relative scale against nearby architecture, vegetation, props and landmarks.

Do not assume that different asset libraries use identical units.

### 2.3 Scale consistency

The same character must maintain a consistent physical world scale across connected scenes unless an intentional scale change is explicitly documented.

Do not independently assign arbitrary root scales to each scene.

### 2.4 Character scale acceptance

- Character must not look disproportionately giant.
- Character must not appear miniature unless the story requires it.
- Character feet must contact the intended ground surface.
- Character must not float, sink or penetrate the environment.
- Character proportions must remain unchanged.
- Nearby environmental objects must provide credible visual scale references.

## 3. ENVIRONMENT INTEGRATION CONTRACT

### 3.1 Environment source authority

Primary environment directory:

`asset3dhtmll\assetenv`

Inspect available environment HTML assets before production.

Preserve the original source assets.

Do not recreate available environments unnecessarily.

### 3.2 Environment hierarchy

Every scene must distinguish:

- Foreground.
- Character interaction area.
- Midground.
- Background.
- Environmental landmarks.
- Relevant props.
- Atmospheric elements.

### 3.3 Character and environment relationship

The environment must provide a believable space for character action.

Check:

- Character access to the intended location.
- Ground contact.
- Object accessibility.
- Walking and movement paths.
- Obstruction and collision.
- Relative dimensions.
- Camera visibility.
- Spatial continuity.

An impressive environment is not successful if it hides the characters or makes them look incorrectly scaled.

## 4. CINEMATOGRAPHY CONTRACT

### 4.1 Mandatory shot specification

Every meaningful shot must define:

- Shot ID.
- Timecode.
- Shot size.
- Camera angle.
- Camera height.
- Camera distance.
- Lens / FOV.
- Camera target.
- Character screen position.
- Character screen occupancy.
- Foreground and background composition.
- Camera movement.
- Movement duration.
- Transition.
- Required visible action.
- Entry and exit framing.

### 4.2 Camera framing

Camera composition must be based on actual subject and environment bounds.

Do not rely exclusively on arbitrary coordinates or guessed camera positions.

Validate the camera's actual frustum.

### 4.3 Proposed screen occupancy guidelines

These are initial production targets, not universal cinematic laws. Adjust them according to the shot's storytelling purpose.

| Shot type | Approximate subject height |
|---|---:|
| Extreme wide | 5–15% |
| Wide | 15–30% |
| Full shot | 30–55% |
| Medium shot | 45–70% |
| Close-up | 65–85% |

For group shots, evaluate the combined character composition as well as individual character visibility.

### 4.4 Framing acceptance

- Important characters remain visible.
- Character faces remain readable.
- Feet are visible in full-body shots.
- No unintended clipping.
- No critical action outside the frame.
- Appropriate headroom and footroom.
- Environment remains recognizable where location context matters.
- Camera movement does not produce unintended framing loss.

### 4.5 Camera movement

Every camera movement must serve a narrative or visual purpose.

Permitted:
- Pan.
- Tilt.
- Dolly.
- Tracking.
- Crane.
- Orbit.
- Pull-back.
- Push-in.
- Static composition.

Avoid:
- Unmotivated orbiting.
- Excessive zoom.
- Abrupt camera movement.
- Uncontrolled rotation.
- Unnecessary camera shake.
- Camera motion that competes with character action.

## 5. CHARACTER PERFORMANCE CONTRACT

Characters must perform meaningful actions rather than simply move from one coordinate to another.

Where appropriate, actions should contain:

1. Anticipation.
2. Main action.
3. Contact or interaction.
4. Follow-through.
5. Recovery.
6. Secondary motion.
7. Emotional reaction.

### Required checks

- Walking mechanics.
- Foot contact.
- Body balance.
- Limb coordination.
- Head orientation.
- Gaze direction.
- Object interaction.
- Reaction timing.
- Expression.
- Animation continuity.

Do not claim full articulation when the source asset does not support it.

## 6. OBJECT INTERACTION CONTRACT

Every meaningful interaction must be validated.

Examples:

- Picking up an object.
- Touching an object.
- Pressing a button.
- Activating a mechanism.
- Carrying an object.
- Placing an object.
- Combining objects.

Required:
- Correct approach.
- Correct contact position.
- Correct timing.
- Correct object state.
- Correct release.
- No visible floating or penetration.
- No unexplained duplication or disappearance.

## 7. STORY AND ACTION READABILITY

Every story beat must be visually understandable without relying on narration.

The audience should understand:

- Who is acting.
- What the character is doing.
- What object or location is involved.
- Why the action matters.
- What changes as a result.
- What happens next.

Mathematical or educational information must be demonstrated through visible events.

Do not use text overlays as a substitute for meaningful animation.

## 8. AUDIO PRODUCTION CONTRACT

### Voice-over

- No AI-generated narration.
- No automatic SpeechSynthesis.
- No default synthetic narrator.
- User supplies final VO recordings.
- VO integration is performed separately.

### Other audio

Ambient sound, music and sound effects may be used where appropriate.

Audio must be:
- Independently controllable.
- Timeline synchronized.
- Seek-safe.
- Free from duplicate playback.
- Properly stopped when leaving a scene.

Subtitles, when requested, must synchronize with the final supplied audio.

## 9. FILM TIMELINE AND CONTINUITY

One authoritative timeline must control:

- Character transforms.
- Character animation.
- Object transforms.
- Environment state.
- Lighting.
- Effects.
- Camera.
- Audio cues.
- Scene transitions.

### Deterministic requirements

The same timestamp must reproduce the same visual state.

Seeking backward must not leave:
- Incorrect object visibility.
- Previous animation poses.
- Old lighting states.
- Incorrect character positions.
- Duplicate sound events.

Every scene must provide:
- Entry state.
- Exit state.
- Character state.
- World state.
- Prop state.
- Camera state.
- Environment state.

The next scene must use the previous accepted handoff.

## 10. RENDERING AND IMAGE QUALITY

Check:

- Resolution.
- Aspect ratio.
- Pixel ratio.
- Color space.
- Tone mapping.
- Exposure.
- Shadow quality.
- Material response.
- Texture quality.
- Lighting balance.
- Fog and atmosphere.
- Transparency sorting.
- Z-fighting.
- Clipping.
- Aliasing.
- Visual contrast.

Avoid excessive bloom, glow, fog or particles that obscure characters and story actions.

## 11. MASTER PLAYER AND SCENE LIFECYCLE

The master player must manage scene lifecycle correctly.

Required:
- Only intended scenes actively update.
- Inactive scenes are paused or suspended.
- Audio ownership is centralized.
- Scene switching is race-safe.
- Seeking is deterministic.
- Scene initialization and teardown are controlled.
- No duplicate animation loops.
- No duplicate audio playback.
- Resources are released when no longer needed.
- Browser performance remains acceptable.

## 12. VALIDATION MATRIX

Each scene requires separate validation.

| Validation gate | Required evidence |
|---|---|
| Source audit | Actual canonical source inspected |
| Scale | Character and environment bounds measured |
| Grounding | Foot contact verified |
| Environment | Correct set and spatial integration |
| Camera | Framing verified at critical timestamps |
| Composition | Subject occupancy and visual hierarchy |
| Character fidelity | Canonical appearance preserved |
| Animation | Required actions and reactions |
| Interaction | Contact and object state |
| Lighting | Character and environment readability |
| Story readability | Events understandable without VO |
| Timeline | Deterministic seeking |
| Continuity | Entry/exit handoff |
| Audio | No duplicate or synthetic VO |
| Runtime | Browser rendering verified |
| Performance | GPU and frame-rate assessment |
| Export | Final video duration and frame integrity |

### Evidence rules

Use:

- PASS
- FAIL
- BLOCKED
- NOT_TESTED

A source-code inspection cannot establish visual PASS.

An HTTP response cannot establish rendering PASS.

A successful WebGL initialization cannot establish cinematic quality.

A scene must be inspected visually at representative critical timestamps.

## 13. REQUIRED VISUAL REGRESSION CHECKPOINTS

At minimum capture:

1. Initial establishing shot.
2. First character appearance.
3. Character interaction.
4. Main action.
5. Critical object interaction.
6. Camera movement midpoint.
7. Final character composition.
8. Scene exit frame.

For continuous shots, inspect intermediate frames, not only the beginning and end.

## 14. FINAL ACCEPTANCE PRINCIPLE

A scene is production-ready only when:

- The character looks correct.
- Character scale is credible.
- The environment is properly integrated.
- Camera composition is readable.
- Character actions are convincing.
- Story events are visually understandable.
- Lighting supports the scene.
- Continuity is preserved.
- Runtime and performance are acceptable.
- Visual evidence supports the acceptance decision.

Technical completion and cinematic acceptance are separate gates.

**FINAL RULE: A RUNNING SCENE IS NOT NECESSARILY A GOOD FILM.**