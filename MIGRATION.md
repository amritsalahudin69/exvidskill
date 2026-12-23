# Migration to EXVIDSkill v1.0.0

## From the PEO-08 candidate

The PEO-08 ZIP contained project-local skill copies at `.github/skills/`, the Python package at `exvidskill_registry_candidate/`, and facial references at `faceexpretion/`. Stable v1.0.0 uses the canonical `buildcharacter/` and `execution/` trees in this repository as installer sources. It also installs the core and facial references into the target project root.

The stable skill instructions and installer contract differ from the candidate copies. The installer intentionally blocks a divergent existing skill or payload; it never silently replaces it.

1. Keep a recoverable copy of the existing candidate installation, including `.github/skills/buildcharacter/`, `.github/skills/execution/`, `exvidskill_registry_candidate/`, and `faceexpretion/`.
2. Compare the backed-up copies with the v1.0.0 source. If they differ, resolve the difference explicitly before installation; do not overwrite local edits.
3. Move the old skill directories aside or remove them only after the backup is verified. Preserve unrelated skills under `.github/skills/`.
4. Run `tsa_tools/install_skills.py install --project-root <project>` from the v1.0.0 package root, then run `verify`.
5. Start the intended host in the target project and confirm both skills resolve from project-local `.github/skills/` paths.

An identical complete installation is idempotent. A partial pair, stale candidate skill copy, or divergent core/reference payload is blocked for manual review.

## From repository review snapshots

The old PEO reports and development experiments are preserved in the external verified backup, not in the stable release payload. The accepted PEO-08 baseline ZIP remains separately identified by SHA-256 in `RELEASE_MANIFEST.json`. The five historical/external provenance warnings and contract adoption states are retained; this release does not waive them.
