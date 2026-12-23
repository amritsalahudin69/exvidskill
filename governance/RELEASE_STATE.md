# EXVIDSkill release state

## Stable package

- **Version:** v1.0.0, the first canonical stable package. No earlier canonical release tag/version was found in the repository history.
- **Baseline:** accepted PEO-08 candidate ZIP, SHA-256 `ef47a5ef9bb367fab62928b3ffa4afc86b652015145375fd4fa86021f000fba3`.
- **Scope:** PEO-01 through PEO-08 are retained within their individually reported and verified scopes. This release consolidates, packages, and documents that accepted scope; it does not broaden runtime claims.
- **Source authority:** `buildcharacter/` owns canonical character identity/capability guidance; `execution/` owns downstream action/cue integration guidance. Scene, camera, production timeline, and visual-provider ownership remain external and explicitly selected.

## Current evidence boundaries

- Python registry, capability declarations/resolution, limited reference motion, action sequencing/state, and selective validation have synthetic/reference test evidence. The motion adapter is limited to `walk` with `IN_PLACE` root motion.
- Facial expression and vowel templates remain separate browser references. The Python core is not bound to the baseline-14 Three.js character.
- Native project-local skill discovery must be verified by the target host after installation; byte verification alone is insufficient.
- Native runtime interoperability, production scene/rendering, audio alignment, actual lip-sync, speech intelligibility, and resource/token savings remain **NOT_TESTED** or **NOT_MEASURED** as applicable.

## Unresolved governance and provenance

- The five historical/external warnings in `governance/provenance_baseline.json` remain unwaived. Strict provenance validation is expected to exit nonzero for those findings.
- Humanoid articulation profile v1.2 is conditional, not universal.
- Proposed event/time/lifecycle, gameplay, and presentation contracts remain **PROPOSED / NOT ADOPTED**. The GLB export contract remains draft guidance.
- Existing motion-source discrepancies and external historical references remain provenance/governance concerns; v1.0.0 does not silently select or promote an authority.
