# TSA CHARACTER MOTION PRODUCTION SUITE — v1.1.0

> **Current snapshot note (R2 candidate):** This migration guide records the original suite. The old motion filename is now a compatibility pointer. Read [Motion authority](MOTION_AUTHORITY.md) for the universal baseline and conditional v1.2 profile. Historical instructions below are not new adoption decisions.

**Purpose:** Establish a consistent production contract for Three.js characters that must perform readable, energetic actions while preserving canonical identity and integrating with real environments.

## Package contents

| File | Purpose |
|---|---|
| `01_WEB_MASTER_v2.2.0_AMENDMENT.md` | Additive amendment for the TSA Web Character Master |
| `02_AGENT_MASTER_v2.2.0_AMENDMENT.md` | Additive amendment for the TSA Agent Character Master |
| `03_CHARACTER_MOTION_CONTRACT_v1.1.0.md` | Complete replacement for Motion Contract v1.0.0 |
| `04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md` | Complete replacement for Spatial Contract v1.0.0 |
| `05_CROSS_CONTRACT_MATRIX_AND_FINISH_LINE.md` | Version alignment, responsibilities, gates, and stop conditions |

## Version decisions

- Web Character Master: target v2.2.0 (additive minor amendment).
- Agent Character Master: target v2.2.0 (additive minor amendment).
- Character Motion & Animation Contract: v1.0.0 → v1.1.0 (complete replacement).
- Spatial & Ground Contact Contract: v1.0.0 → v1.1.0 (complete replacement).

These are minor revisions because they preserve the existing character identity, Three.js scene conventions, canonical-source rules, and separation between character and environment. They add explicit motion production roles, shared-engine/adapter boundaries, readiness states, measurable acceptance, and bounded stop conditions.

## Important application rule

The Web Master and Agent Master documents are supplied as **amendments**, not as complete reconstructions of the master documents. Apply each amendment to the exact existing master source, preserve all unaffected sections, update its version/header and companion references, and save the resulting full document as v2.2.0.

Before applying, inspect the actual master filename and version in the repository. If the source is not v2.1.0, do not blindly apply this amendment: reconcile the amendment against the actual source version first. Do not replace an entire master document with the amendment file.

The Motion and Spatial contracts are complete replacement documents. Retain v1.0.0 as historical baseline.

## Companion scope

This suite does not replace:
- `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md`
- `TSA_UNIVERSAL_THREEJS_TO_GLB_CONTRACT_v1.0.0.md`
- film/video breakdown contracts;
- asset-specific canonical source specifications.

Those contracts remain authoritative in their own domains. This suite defines the character-motion and spatial handshake for Three.js production.

## Migration order

1. Preserve copies/hashes of the current master and contract documents.
2. Inspect the actual master filenames, versions, and companion references.
3. Apply the Web Master amendment and save the full v2.2.0 document.
4. Apply the Agent Master amendment and save the full v2.2.0 document.
5. Replace the active Motion Contract with v1.1.0.
6. Replace the active Spatial Contract with v1.1.0.
7. Complete the static checklist in file 05.
8. Only then use the aligned suite for new character production.

## Evidence boundary

This package revises contracts only. It does not certify the current repository, shared motion runtime, NB_02 pilot, any other character, or any environment. It does not authorize an agent to build a new engine by assumption.

Before implementation, inspect the relevant source dependency cone and classify the existing architecture as `REUSE`, `EXTEND`, or `BUILD`. If source access is incomplete, report `BLOCKED`; do not guess.
