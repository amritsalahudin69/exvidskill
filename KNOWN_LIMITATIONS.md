# Known limitations

## Executable Python reference core

- The package is not a full animation engine, character generator, scene runtime, renderer, or production pipeline.
- `ReferenceLocalTransformAdapter` evaluates only the included synthetic `walk` capability using the existing `IN_PLACE` root-motion policy. It does not provide world/root trajectory motion or prove compatibility with an external rig.
- Capability resolution is declaration-based. A `RESOLVED_DECLARATION` result is not runtime verification.
- Action sequencing and character state use caller-supplied time. The package does not own a competing clock, scene placement, camera, production timeline, or lifecycle.
- The selective validation planner chooses obligations and classifies caller-supplied evidence. It does not execute tests, authenticate evidence artifacts, or infer a passing result.

## Facial reference

- The accepted expression and vowel templates and baseline-14 HTML demo are independent browser-side references; no adapter binds Python core outputs to their Three.js objects or controls.
- The browser demo loads Three.js from a CDN. This is not a dependency of the Python core.
- Browser control execution was exercised in PEO-08, but user visual acceptance and production visual readability are not certified. Lip-sync, speech intelligibility, and audio alignment are **NOT_TESTED**.
- The PEO-08 vowel/control evidence does not establish that all facial presets are perceptually distinct or suitable for every character.

## External production and governance

- Native interoperability with TSAVSkill `/scene-production`, any selected renderer, and VIDSOFT is **NOT_TESTED**. No integration is implied by the role-routing documentation.
- Scene production and production rendering were not performed for this release.
- Humanoid articulation profile v1.2 remains conditional. Proposed event/time/lifecycle, gameplay, and presentation contracts remain **PROPOSED / NOT ADOPTED**. The GLB export contract remains draft guidance.
- Five recorded provenance warnings remain visible in `governance/provenance_baseline.json`; strict provenance validation is not a clean pass. The release does not reconcile or waive these historical/external references.
- Resource/token savings are **NOT_MEASURED**. No license declaration was supplied.
