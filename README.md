# TSA Protocol

TSA Protocol is a contract-based repository for producing and validating Three.js character assets and HTML-based media projects. It separates character construction from downstream production and keeps evidence, ownership, adoption status, and stop conditions explicit.

The repository has two main production areas:

- **`/buildcharacter`**: character identity, geometry, rigging, motion, spatial grounding, Three.js integration, GLB conversion, and character-level validation.
- **`/execution`**: films, games, interactive simulations, replay and lifecycle behavior, presentation, audio, camera, VFX, and reusable runtime quality gates.

These areas are complementary. Build Character creates and validates canonical character assets; Execution consumes approved capabilities without silently rebuilding or changing the canonical asset.

> **Current implementation status:** this repository contains the TSA contract sources and Python validation tooling. It does not yet contain a registered `/buildcharacter` or `/execution` skill implementation. Slash-command examples below describe the intended skill interface and must not be reported as already registered.

## Production philosophy

TSA work is evidence-first:

1. Preserve the known-good baseline.
2. Inspect only the relevant dependency cone.
3. Reuse, extend, or build only after evidence supports the decision.
4. Make the smallest reversible change.
5. Distinguish syntax, startup, runtime, motion, visual, and spatial evidence.
6. Report `PASS`, `FAIL`, `PARTIAL`, `NOT TESTED`, or `BLOCKED` explicitly.
7. Stop rather than infer unverified runtime correctness.

This architecture solves two recurring problems: contract authority becomes ambiguous, and a static document can be mistaken for runtime validation. Status, version, hash, and ownership are therefore handled as separate evidence.

## Highlights

- Two-root architecture: character production and downstream execution.
- Nested functional contract domains for core handling, gameplay, film, presentation, and reuse.
- Explicit proposed, active, project-specific, historical, and reusable states.
- Exact SHA-256 duplicate detection.
- Filename/header version drift checks.
- Broken-reference and missing-metadata checks.
- Standard-library Python tooling with JSON and text reporting.
- Isolated fixtures for positive and negative validation.
- No automatic adoption, filename rename, contract deletion, or source rewrite.

## Architecture

```text
TSA protocol/
├── buildcharacter/
│   ├── 00_README_AND_MIGRATION.md
│   ├── 01_WEB_MASTER_v2.2.0_AMENDMENT.md
│   ├── 02_AGENT_MASTER_v2.2.0_AMENDMENT.md
│   ├── 03_CHARACTER_MOTION_CONTRACT_v1.1.0.md
│   ├── 04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md
│   ├── 05_CROSS_CONTRACT_MATRIX_AND_FINISH_LINE.md
│   ├── 06_TSA_MATH_FILM_EVIDENCE_TO_REUSE_QUALITY_GATE_CONTRACT_v1.0.0.md
│   ├── MASTER PROMPT — REALISTIC 3D PRODUCTION.md
│   ├── TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md
│   └── TSA_UNIVERSAL_THREEJS_TO_GLB_CONTRACT_v1.0.0.md
├── execution/
│   ├── corehandling/
│   ├── gameplayexecution/
│   ├── motionnadfilem/
│   ├── presentationhandling/
│   ├── reuse/
│   ├── COREHANDLING_CROSS_CONTRACT_REVIEW.md
│   ├── TSA_PROTOCOL_FULL_AUDIT_REPORT.md
│   ├── TSA_R0_GOVERNANCE_RECONCILIATION.md
│   └── TSA_SIX_CONTRACT_CROSS_AUDIT.md
├── tsa_tools/
│   ├── __init__.py
│   ├── common.py
│   ├── contract_validator.py
│   ├── duplicate_validator.py
│   ├── validate_tsa.py
│   ├── README.md
│   └── tests/
│       └── test_tsa_tools.py
└── README.md
```

### Functional domains

| Domain | Responsibility |
|---|---|
| `buildcharacter/` | Canonical character production and character-level integration |
| `execution/corehandling/` | Shared control events, time/replay, and lifecycle handshake |
| `execution/gameplayexecution/` | Gameplay workflow, input/AI/physics, and delivered-game quality gates |
| `execution/motionnadfilem/` | Film breakdown/execution, character motion, cinematic quality, and NB-specific regressions |
| `execution/presentationhandling/` | UI, audio/SFX/music, camera/cinematics, materials/VFX/environment |
| `execution/reuse/` | HTML runtime and reusable math/NB film evidence |

These subfolders are **contract domains**, not independent skills. `/buildcharacter` and `/execution` are the two intended production entry points.

## Requirements

- **Verified coding-agent environment:** GitHub Copilot CLI is verified through this build's skill documentation. Its project skill locations are `.github/skills/`, `.agents/skills/`, and `.claude/skills/`; `copilot skill list` lists discovered skills.
- **Python:** Python 3. No third-party package is required for the validators.
- **Git:** required for cloning and verifying repository remotes.
- **Three.js/browser validation:** required only for downstream runtime and visual production; no local browser test package or Three.js version is declared and validated by this repository.
- **Operating environment:** Linux, macOS, or Windows is expected to support the standard-library Python scripts; paths should be supplied in the platform's native form.

No compatibility is claimed for other coding-agent platforms unless separately tested.

## Installation 

```text
Install TSA VSkills from this GitHub repository:
https://github.com/amritsalahudin69/exvidskill

Read the repository's README and inspect its tsa_tools/ directories.
Install the complete vskills, scene-production, and nine vid* skills into
tsa_tools/ in my CURRENT project, preserving each skill's nested
references and scripts. Do not alter unrelated existing skills or files.
If a target skill already exists, show the conflict before overwriting.
Do not install the project's test fixtures as skills.

After copying, reload skills with /skills reload if supported, then verify
with /skills list (or AI Agent skill list from the terminal). Check all 11
names: buildcharacter and execution

Report the actual files installed, exact destination, detected skills,
missing dependencies, and any commands you could not execute. Never claim
installation PASS without verifying the local files and discovery result.
```

### OR

### 1. Clone the repository

The verified remote is SSH:

```bash
git clone git@github.com:amritsalahudin69/exvidskill.git
cd exvidskill
```

An HTTPS or GitHub CLI clone should be used only after confirming the repository URL and publication status for the target host.

### 2. Identify the contract roots

The sources are in:

```text
TSA protocol/buildcharacter/
TSA protocol/execution/
```

Keep every nested Markdown file and reference. The functional directories under `execution/` are not separate skill packages.

### 3. Install skill wrappers, when implementing them

For GitHub Copilot CLI project discovery, the supported project locations include:

```text
.github/skills/
.agents/skills/
.claude/skills/
```

A skill package requires a `SKILL.md` entry file. This repository does not yet provide `/buildcharacter/SKILL.md` or `/execution/SKILL.md`; do not claim the slash commands are registered until wrappers are added and discovered.

Use `copilot skill add <directory>` for a custom skill directory or copy a wrapper package into a supported project location. Preserve the complete contract tree beneath the wrapper.

### 4. Reload and verify

Start a fresh Copilot CLI session or reload skill discovery, then run:

```bash
copilot skill list
```

Verify the intended skill name appears before using its slash command.

### Updating existing installations

- Back up any local modifications before replacing a contract tree.
- Keep canonical and synchronized copies explicit.
- Do not overwrite project-specific copies with the repository baseline.
- Run the integrated validator before and after an update.
- If a skill implementation exists locally, update only the contract files covered by the wrapper and preserve the wrapper's local configuration.

## Skill catalog

### `/buildcharacter`

Intended capabilities:

- Image-to-3D character construction from PNG/JPG.
- Canonical identity and geometry preservation.
- Facial features and articulation.
- Motion and rigging semantics.
- Spatial and ground-contact integration.
- Three.js native conversion.
- GLB export and round-trip validation.
- Character-level evidence and stop conditions.

Use it when the deliverable is a canonical character asset or character capability.

### `/execution`

Intended capabilities:

- HTML film and story breakdown production.
- Three.js or HTML game development.
- Interactive simulation and replay.
- Shared event, state, timing, and lifecycle handling.
- Gameplay, input, AI, and physics.
- UI, audio, camera, materials, VFX, and environment effects.
- Reusable math and NB-specific integration gates.

Use it when the deliverable is a downstream film, game, or interactive runtime.

The skills are complementary: character construction is not a replacement for scene production, and Execution must not silently rewrite a canonical character.

## CLI usage examples

Slash commands are available only after `/buildcharacter` and `/execution` skill wrappers are registered. Natural-language prompts can be used in Copilot CLI even when no slash command is available.

1. **Build a character from PNG/JPG**

   ```text
   /buildcharacter Build a canonical Three.js character from assets/character.png; preserve identity, declare rig capabilities, and stop if reference evidence is insufficient.
   ```

2. **Inspect and improve an existing character**

   ```text
   /buildcharacter Inspect the existing character at asset3dhtmll/character; reuse current controls, report missing motion capabilities, and make the smallest reversible fix.
   ```

3. **Convert Three.js to GLB**

   ```text
   /buildcharacter Convert the approved Three.js character to GLB and report export evidence, known deviations, and round-trip validation.
   ```

4. **Reuse a canonical character in a film**

   ```text
   /execution Integrate the approved character asset into a film shot list; do not alter canonical geometry or material ownership.
   ```

5. **Create an HTML film**

   ```text
   /execution Create an HTML film from this story bible and shot breakdown, using the local asset dependency cone.
   ```

6. **Create a Three.js game**

   ```text
   /execution Build a Three.js game using the gameplay execution contracts; distinguish workflow, domain handling, and final acceptance gates.
   ```

7. **Create an interactive physics simulation**

   ```text
   /execution Create a live fixed-step physics simulation with explicit state ownership and replay semantics.
   ```

8. **Implement UI and feedback**

   ```text
   /execution Implement UI interaction and feedback using the presentation handling contracts.
   ```

9. **Implement audio and sound effects**

   ```text
   /execution Add audio, SFX, and music handling with explicit ownership and deduplication rules.
   ```

10. **Control camera and cinematics**

    ```text
    /execution Implement camera and cinematic handling for this film or game mode.
    ```

11. **Implement material and environmental effects**

    ```text
    /execution Add material, VFX, and environment effects while preserving character and scene authority boundaries.
    ```

Before slash commands exist, equivalent ordinary prompts should explicitly name the contract root and relevant domain:

```text
Inspect TSA protocol/buildcharacter/ for character motion and spatial requirements.
```

## Skill combination

- **Build Character, then Execution:** build and validate an asset in Build Character; pass the resulting canonical capability and hash to Execution.
- **Character reuse in a game:** load the approved asset; do not mutate it for input, AI, physics, or scene-specific work.
- **Character reuse in a film:** consume motion and spatial capabilities; keep film timing, camera, and story ownership in Execution.
- **Shared workflow:** use Build Character for canonical asset authority and Execution for domain integration, replay, presentation, and runtime evidence.

The two skill areas must not perform one another's authority automatically.

## Python tooling

Run commands from `TSA protocol/`.

### `tsa_tools/contract_validator.py`

Purpose: discover nested production Markdown, validate recognizable metadata and filename/header versions, detect empty documents, and check explicit structured references.

```bash
python3 tsa_tools/contract_validator.py
python3 tsa_tools/contract_validator.py /path/to/TSA/protocol
python3 tsa_tools/contract_validator.py --format json
```

Arguments:

- Optional positional root path.
- `--format text|json`.

Exit code `1` if any `ERROR` is found; `0` otherwise. `WARNING` findings do not fail this validator by default.

### `tsa_tools/duplicate_validator.py`

Purpose: detect exact byte-identical Markdown contracts with full SHA-256 hashes.

```bash
python3 tsa_tools/duplicate_validator.py
python3 tsa_tools/duplicate_validator.py --strict
python3 tsa_tools/duplicate_validator.py --format json
```

Arguments:

- Optional positional root path.
- `--strict` to fail on duplicate groups.
- `--format text|json`.

Exit code `1` only with `--strict` and at least one duplicate group.

### `tsa_tools/validate_tsa.py`

Purpose: run the contract, reference, duplicate, and required production-root checks together.

```bash
python3 tsa_tools/validate_tsa.py
python3 tsa_tools/validate_tsa.py --strict
python3 tsa_tools/validate_tsa.py /path/to/TSA/protocol --format json
```

Arguments:

- Optional positional root path.
- `--strict` to fail on any finding.
- `--format text|json`.

Exit code `1` for `ERROR`, or for any finding under `--strict`; exit `0` if there are only warnings or no findings.

### Example successful output

```text
PASS: no findings
SUMMARY: 0 finding(s)
```

Actual successful fixture validation also exits with code `0`.

### Example repository finding

```text
[WARNING] EXACT_DUPLICATE buildcharacter/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md, execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md: SHA-256 e3b603e9bab...; exact duplicate requires canonical/distribution decision
[WARNING] VERSION_MISMATCH execution/reuse/TSA_NB_CHARACTER_MATH_MOTION_CINEMATIC_CONTRACT_v1.0.0.md: Filename version 1.0.0 differs from header version 3.1.0
SUMMARY: ERROR=16, WARNING=5
```

The integrated validator currently reports known reconciliation and stale-reference findings. It does not rewrite those sources.

### Tests

```bash
python3 -m compileall -q tsa_tools
python3 -m unittest discover -s tsa_tools/tests -p 'test_*.py' -v
```

Tests use isolated temporary directories and do not modify production contracts.

## Validation and quality assurance

The validators can verify:

- Markdown discovery in both roots and nested domains.
- Recognizable contract version and status metadata.
- Filename/header version consistency.
- Exact duplicate SHA-256 content.
- Explicit broken references.
- Empty or unreadable Markdown.
- Required production roots.
- Deterministic text/JSON output and exit codes.

Human judgment is required for:

- Semantic contradictions.
- Adoption decisions.
- Whether an exact duplicate is canonical or an intended synchronized copy.
- Runtime/API behavior.
- Browser and visual correctness.
- Whether a filename or header is deliberately a compatibility alias.
- Historical versus active authority.

Status interpretation:

- `ADOPTED / ACTIVE`: production authority within declared scope.
- `PROPOSED / NOT ADOPTED`: candidate guidance only.
- `LOCKED / PROJECT-SPECIFIC`: mandatory only within the declared project.
- `HISTORICAL / SUPERSEDED`: provenance and review evidence.
- `REFERENCE / REUSABLE`: reusable only after compatibility evidence.
- `NOT TESTED`: no runtime or visual acceptance claim.

A structural pass is not a runtime pass and is not a visual pass.

## Troubleshooting

### Skill not detected

- Confirm a skill package contains `SKILL.md`.
- Confirm the package is under a supported project skill location.
- Run `copilot skill list`.
- Start a fresh agent session after copying or changing skill files.

### Missing contract references

Run `contract_validator.py --format json`. Inspect the exact source path and line, then reconcile the intended active filename. Do not add a guessed alias.

### Version mismatch

Treat a filename/header mismatch as a compatibility question. The validator reports the mismatch; it does not choose a canonical revision.

### Duplicate contract warning

Confirm whether the pair is a canonical source plus synchronized distribution copy or an accidental drift. Preserve both until authority is declared.

### Python execution error

Use Python 3 and run commands from `TSA protocol/`:

```bash
python3 --version
python3 tsa_tools/validate_tsa.py
```

### Invalid metadata

Add recognizable headers such as `**Version:** 1.0.0` and `**Status:** Proposed`, where the document is an actual contract. Guidance, audits, matrices, and historical reports are not automatically contracts.

### Failed validation

Separate `ERROR`, `WARNING`, and runtime/visual evidence. Structural findings are actionable only when the source reference or metadata is genuinely incorrect. Preserve proposed and historical states.

### Missing dependencies

The Python tools require only Python 3's standard library. Browser, Three.js, GLB, or runtime dependencies belong to downstream production and must be declared and tested separately.

## Repository structure

See the actual final directory tree in [Architecture](#architecture). The most important maintenance boundaries are:

- `buildcharacter/`: character construction authority and assets/contracts.
- `execution/`: downstream production domains.
- `tsa_tools/`: repository tooling and tests.
- `README.md`: this public entry point.

## Project status and limitations

### Implemented

- Contract discovery and metadata/version checks.
- Exact SHA-256 duplicate detection.
- Explicit reference checks.
- Integrated JSON/text validation.
- Isolated unittest coverage.
- Public repository documentation.

### Validated

- Python syntax.
- Positive and negative fixtures.
- Nested Unicode/special-character discovery.
- Repeated deterministic JSON output.
- Existing contract SHA-256 evidence.

### Proposed or not adopted

Several execution contracts remain explicitly proposed and are not upgraded by folder placement or validator presence. Version and canonical-location reconciliation may require separate human approval.

### Not tested

- Agent slash-command registration as `/buildcharacter` or `/execution`.
- Browser rendering.
- Three.js runtime behavior.
- GLB round-trip fidelity.
- Film/game visual acceptance.
- Physics, replay, camera, audio, and VFX runtime behavior.

No external runtime PASS is claimed.

### Future development

Registering actual skill entry files and skill routing is separate future work. It must preserve source authority and must not be represented as an implemented capability merely because contract sources exist.

## Contribution and maintenance

### Add a contract

1. Place it under `buildcharacter/` or an appropriate existing `execution/` functional domain.
2. Add recognizable `**Version:**` and `**Status:**` headers for contract documents.
3. Preserve proposed, project-specific, and historical classifications.
4. Use real relative Markdown references.
5. Run the test suite and integrated validator.
6. Review every finding as human governance evidence; do not force a PASS.

### Update an existing contract

- Preserve source authority and do not silently supersede it.
- Update every synchronized copy only after the canonical/distribution decision is explicit.
- Keep the full content hash for the changed contract.
- Do not automatically rename a file or promote proposed content.
- Preserve historical reports unchanged unless superseding them with a clearly dated document.

### Contribution validation

```bash
python3 -m compileall -q tsa_tools
python3 -m unittest discover -s tsa_tools/tests -p 'test_*.py' -v
python3 tsa_tools/validate_tsa.py --format json
```

Submit only source changes and tooling changes supported by test evidence. Browser or visual changes require separate runtime evidence.

## License

No license file or license declaration was found in this repository snapshot. Licensing is not claimed until a license is explicitly added and verified.
