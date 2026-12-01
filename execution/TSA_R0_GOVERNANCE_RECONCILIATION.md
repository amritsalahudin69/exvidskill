# TSA R0 — GOVERNANCE RECONCILIATION DECISION SHEET

**Basis:** `TSA protocol.zip` snapshot supplied by the user  
**Purpose:** Resolve source identity, duplicate handling, version/reference drift and adoption routing before creating `/buildcharacter` and `/execution`.  
**Status:** `RECOMMENDATIONS READY — USER DECISIONS REQUIRED`  
**Repository changes:** None.

---

## 1. Decisions recommended

| ID | Issue | Evidence from archive | Recommended decision |
|---|---|---|---|
| R0-01 | Character Motion appears in both roots | Exact byte-identical files; SHA-256 `e3b603e9bab7cd08273d9f463650bc1638237cd68cf9afb4ab1ae396bc43bf77` | Keep one canonical source under `buildcharacter/`. Execution consumes it as a shared cross-domain contract. If Execution must be distributed standalone, package a generated mirror and verify hash parity; do not maintain two manually edited authorities. |
| R0-02 | Math Film Evidence appears in both roots | Exact byte-identical files; SHA-256 `a6001468c08c567b3f69aed86659ab1ee0a43dbd6575a21d1f7bff2402484782` | Canonical home should be `execution/reuse/`. It governs math-film/scene evidence, not character asset construction. Remove the `buildcharacter/` copy only after confirming no external build workflow depends on its path; update `MASTER PROMPT — REALISTIC 3D PRODUCTION.md` to point to the Execution canonical path or mark it a cross-skill dependency. |
| R0-03 | Math Evidence filename says v1.0.0 but header says v1.1.0 | Both duplicate copies show the same mismatch | Treat header `1.1.0` as the content's declared revision for now; do not rename until source provenance/approval confirms it. Then rename both references consistently to a v1.1.0 filename or explicitly document a compatibility alias. |
| R0-04 | NB reusable contract filename says v1.0.0 but header says v3.1.0 | `execution/reuse/TSA_NB_CHARACTER_MATH_MOTION_CINEMATIC_CONTRACT_v1.0.0.md`; header says v3.1.0 and says adoption depends on explicit approval + verified reference integration | Do not treat v3.1.0 as adopted. Preserve current file as a proposed v3.1.0 update. Rename only after confirming the intended historical filename and approval; likely use a v3.1.0 filename to match content, but this requires user confirmation. |
| R0-05 | GLB contract points to obsolete asset-to-ThreeJS filename | GLB contract repeatedly references `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md`; archive contains `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md`, which explicitly supersedes v1.0.0 | Update companion references to the actual v1.1.0_NATIVE contract only after confirming that contract is the active adopted source. Do not leave links pointing to a missing filename. |
| R0-06 | Build Character README lists old companion contract filenames | `00_README_AND_MIGRATION.md` still lists asset-to-ThreeJS v1.0.0 and GLB v1.0.0; asset-to-ThreeJS v1.1.0_NATIVE exists | Update README companion list and migration notes to actual current filenames/statuses after source approval. |
| R0-07 | Historical audit reports describe earlier paths | Cross-audit refers to earlier `corehandling/` and `gameplay/` placement; current archive nests them under `execution/` | Preserve historical reports unchanged. Add a new current-path audit/index or a dated superseding note; do not rewrite history as if the earlier audit examined this exact tree. |

---

## 2. Source authority recommendations

### Build Character
- Canonical character source, geometry, identity, material defaults, rig, supported action API, spatial/contact metadata and export integrity belong to this lifecycle.
- Character Motion is shared semantic authority for motion capability, but Build Character owns producing and validating the character's supported capability.
- Asset-to-ThreeJS v1.1.0_NATIVE should be treated as the current candidate/source only if its adoption status is confirmed.
- ThreeJS-to-GLB v1.0.0 is explicitly `Draft for TSA adoption`; it must remain proposed until approved and round-trip evidence exists.

### Execution
- Owns film/game/simulation production and runtime integration.
- Owns `corehandling`, `gameplayexecution`, `motionnadfilem`, `presentationhandling`, and `reuse` routing.
- Consumes canonical character assets and their declared capabilities; it must not silently rebuild or mutate canonical assets to solve scene problems.
- Math Film Evidence belongs here as a conditional film/scene quality contract.
- NB-specific contracts remain conditional to NB projects and must not become universal defaults.

---

## 3. Adoption status must be explicit in skill routing

The skill must distinguish at least:

- `ADOPTED / ACTIVE`: may be invoked as production authority within declared scope.
- `PROPOSED / NOT ADOPTED`: candidate guidance only; do not enforce as a mandatory contract unless the user explicitly selects it for a trial.
- `LOCKED / PROJECT-SPECIFIC`: mandatory only for the named project/scope.
- `HISTORICAL / SUPERSEDED`: useful for provenance, not active authority.
- `REFERENCE / REUSABLE`: can be reused only when project/runtime/interface compatibility is demonstrated.
- `NOT_TESTED`: no runtime/visual acceptance claim.

Folder placement alone must never upgrade a document's status.

---

## 4. User decisions required before R0 can close

Please approve or correct these five policy decisions:

1. **Character Motion duplicate:** canonical under `buildcharacter/`, Execution references it; standalone Execution packaging may carry a generated hash-verified mirror.
2. **Math Film Evidence duplicate:** canonical under `execution/reuse/`; remove the Build Character duplicate only after updating the Master Prompt dependency.
3. **Math Evidence version mismatch:** header v1.1.0 is the intended content revision; rename filename/references to v1.1.0 after approval.
4. **NB reusable contract mismatch:** preserve as proposed v3.1.0; rename filename to v3.1.0 only after confirming provenance; do not mark adopted.
5. **Asset-to-ThreeJS companion:** v1.1.0_NATIVE is intended to supersede v1.0.0 in all companion references, subject to confirming it is the approved active contract.

No source files should be renamed, moved, deleted or edited until these decisions are confirmed.

---

## 5. R0 exit criteria

R0 is complete only when:
- canonical location/authority is declared for shared contracts;
- duplicate distribution policy is selected;
- filename/header mismatches are resolved or explicitly recorded as compatibility aliases;
- no active contract points to a missing/superseded filename without explanation;
- adopted/proposed/project-specific/historical statuses are preserved;
- a full-content hash registry exists for the exact reconciled snapshot.

**STOP:** This sheet is a recommendation and decision request, not authorization to mutate the repository.
