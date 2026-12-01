# TSA — CROSS-CONTRACT MATRIX, MIGRATION CHECKLIST & FINISH LINE

**Applies to:** Web Master v2.2.0, Agent Master v2.2.0, Motion Contract v1.1.0, Spatial Contract v1.1.0.

## 1. OWNERSHIP MATRIX

| Requirement | Web Master | Agent Master | Motion Contract | Spatial Contract | Owner |
|---|---|---|---|---|---|
| Canonical identity/source | Required | Audit/preserve | Preserve | N/A | Character |
| Body plan | Declare | Inspect | Rig-selection basis | Contact basis | Character |
| Articulation map | Required | Audit/build | Required | Support points only | Character |
| Shared action semantics | Adapter requirement | REUSE/EXTEND/BUILD audit | Authoritative | Contact phases | Shared engine |
| Tempo profiles | Declare role | Inspect/integrate | Authoritative | N/A | Shared engine |
| Root-motion ownership | Declare | Identify | One owner/action | Respect mapping | Explicit owner |
| Root/origin/bounds | Declare | Inspect | Consume | Spatial authority | Character |
| Contact profile | Declare | Inspect/map | Use | Spatial authority | Character |
| Walkable provider | Integration input | Inspect | Consume | Environment authority | Environment |
| Grounding solver | Do not duplicate | Inspect | Coordinate | Scene responsibility | Scene |
| Camera/readability | Preview/integration | Inspect | Visual evidence | Contact visibility | Scene |
| Determinism/lifecycle | Interface | Validate scope | Authoritative | Repeat placement | Engine/adapter |
| Readiness status | Report | Evidence | Motion conformance | Integration | Each layer |

## 2. REUSE / EXTEND / BUILD DECISION EVIDENCE

The agent must inspect the relevant dependency cone before deciding:
- character HTML/source and imports;
- shared runtime modules and package entry points;
- existing controller/action/state modules;
- existing animation utilities and tests;
- existing NB_02 pilot and harness;
- spatial provider and grounding solver.

Decision:
- `REUSE`: a shared engine already satisfies the required semantics.
- `EXTEND`: a shared engine exists but defined capabilities are missing.
- `BUILD`: no suitable shared engine exists after relevant source inspection.

A missing `walk` branch in one HTML file is not proof that the repository lacks a shared engine. Repository-wide absence cannot be claimed from a narrow source sample. If source access is incomplete, decision is `BLOCKED`, not `BUILD`.

The decision record must list exact paths/symbols inspected, capabilities found, capabilities missing, and why the selected option is the smallest safe change.

## 3. VALIDATION COST POLICY

| Change | Required validation |
|---|---|
| New character, shared engine unchanged | Character Level C + relevant Scene Level I |
| Shared engine introduced/materially changed | Engine Level E, then affected adapters |
| Character adapter changed only | That character Level C |
| Environment provider changed | Environment checks + affected Scene Level I |
| Camera/shot changed only | Camera/action-readability checks |
| Contact solver changed | Contact regression on affected character/environment pairs |
| Documentation-only update | Static cross-contract consistency only |

Do not rerun the complete shared-engine suite for every character. Do not inherit NB_02's PASS for any other character.

## 4. ONE BOUNDED FIRST PRODUCTION IMPLEMENTATION

The first implementation task begins with a source audit and REUSE/EXTEND/BUILD decision. It must not begin by creating a new engine by assumption.

### Preconditions

- Active Web/Agent/Motion/Spatial contract versions are aligned.
- Canonical character source and hash are known.
- Shared runtime dependency cone is inspected.
- NB_02 pilot/harness source and current status are inspected.
- Required action profile is declared.
- Named target environment/provider is known if grounded integration is in scope.
- Contact tolerances are declared before quantitative contact claims.

### Acceptance criteria

- Shared engine decision is evidenced by paths/symbols.
- Canonical geometry/identity remains intact.
- Character adapter maps real rig controls.
- Required locomotion is articulated, not root-only.
- `STANDARD` and `ENERGETIC` profiles are visibly and measurably distinguishable.
- Acceleration/deceleration couples to gait/propulsion.
- Jump/landing/dodge/recovery work when required and applicable.
- Transitions and reset do not accumulate transforms.
- Deterministic seeking passes declared tolerance.
- Ground contact passes predeclared world-unit tolerance when scene integration is in scope.
- Evidence is recorded for each required action.

### Stop conditions

Stop `BLOCKED` if:
- canonical source is missing/ambiguous;
- shared runtime dependency scope cannot be inspected;
- requested action requires destructive canonical identity change;
- required environment provider is unavailable;
- quantitative contact PASS is requested without declared tolerances.

Stop `FAIL` when an acceptance criterion is violated. Record the responsible layer and smallest corrective action. Do not add unrelated tests to compensate.

The implementation task is finished when all applicable acceptance criteria pass or a precise blocker is documented, changed files/source hashes are reported, and no unresolved critical defect remains. No open-ended validation loop.

## 5. STATIC MIGRATION CHECKLIST

- [ ] Web Master header says v2.2.0.
- [ ] Web Master points to Agent Master v2.2.0.
- [ ] Web Master points to Motion v1.1.0.
- [ ] Web Master points to Spatial v1.1.0.
- [ ] Agent Master header says v2.2.0.
- [ ] Agent Master points to Motion v1.1.0 and Spatial v1.1.0.
- [ ] Motion Contract says v1.1.0 and references Spatial v1.1.0.
- [ ] Spatial Contract says v1.1.0 and references the correct masters.
- [ ] No active header points to a superseded contract version.
- [ ] REUSE/EXTEND/BUILD gate is present.
- [ ] Engine/character/scene validation levels are distinct.
- [ ] Readiness states and stop conditions are explicit.
- [ ] No runtime PASS is claimed by this documentation-only migration.

## 6. FINAL SCOPE LOCK

This package changes contracts only. It does not:
- implement a shared motion engine;
- modify NB_02 or other canonical HTML;
- propagate motion to the cast;
- modify environment assets;
- run browser tests;
- certify runtime readiness.

Those are separate implementation tasks and may begin only after repository source audit selects REUSE, EXTEND, or BUILD.
