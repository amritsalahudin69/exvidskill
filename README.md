<div align="center">

# EXVIDSkill

### Character Engineering & Production Execution for AI Agents

**Preserve canonical characters. Execute approved production intent. Validate with evidence.**

A modular, contract-driven framework that helps AI agents engineer reusable character capabilities and execute approved film, game, and interactive-production briefs. EXVIDSkill defines responsibilities and evidence requirements; it is not itself a renderer or production runtime.

![Core skills](https://img.shields.io/badge/core_skills-2-blue)
![Installer](https://img.shields.io/badge/installer-Python_standard_library-brightgreen)
![Release status](https://img.shields.io/badge/release-review_candidate-orange)

[Core skills](#meet-the-core-skills) · [Architecture](#modular-production-architecture) · [Installation](#installation) · [Quick start](#quick-start) · [Validation](#validation-and-project-status)

</div>

---

## Meet the core skills

EXVIDSkill pairs two complementary domains: **`/buildcharacter`** engineers a reusable character and declares what it can do; **`/execution`** coordinates approved production intent around those capabilities. Use only the contracts relevant to the project and preserve each domain's authority.

> EXVIDSkill provides agent-facing workflows and contracts, not an automatic character generator, renderer, camera system, or film/game runtime.

## Visual showcase

No screenshots, videos, GIFs, or other production media are tracked in this repository snapshot. The source-based architecture diagrams below are the visual overview; they are not render or runtime results.

<table>
<tr>
<td width="50%" valign="top">

### [Build Character](buildcharacter/SKILL.md)

Preserve identity and geometry while defining a character's body plan, rig, articulation, motion capability, contact profile, and asset evidence.

</td>
<td width="50%" valign="top">

### [Execution](execution/SKILL.md)

Coordinate approved Story Bible intent, action cues, timing, character capabilities, spatial integration, and production validation without taking over scene or renderer ownership.

</td>
</tr>
</table>

## Production architecture

~~~mermaid
flowchart TD
    I[Approved Story Bible / production brief] --> E[EXVIDSkill /execution]
    A[Approved character source] --> B[EXVIDSkill /buildcharacter]
    B --> C[Canonical character + declared capabilities]
    C --> E
    E --> H[Action cues + integration handoff]
    H --> S[Selected scene-production / backend owner]
    S --> O[Requested production output]
    O --> V[Validation evidence]
~~~

The two domains share contracts and evidence, but not unrestricted ownership. Execution must not silently rebuild the canonical character or change its identity to solve a scene problem. Build Character does not take ownership of a film's story, camera, shot timing or gameplay.

## Build Character

The character production domain describes how to construct or integrate a canonical character, preserve its identity and establish the motion and spatial interfaces required by downstream production.

### Character pipeline

~~~mermaid
flowchart LR
    A[Approved Reference or Existing Asset] --> B[Character Construction / Native Conversion]
    B --> C[Geometry + Materials + Rig]
    C --> D[Motion and Contact Interfaces]
    D --> E[Character Validation]
    E --> F[Reusable Canonical Character]
~~~

| Contract area | What it governs |
| --- | --- |
| [Character production suite](buildcharacter/00_README_AND_MIGRATION.md) | Migration and alignment of character-production contracts |
| [Web master amendment](buildcharacter/01_WEB_MASTER_v2.2.0_AMENDMENT.md) and [agent master amendment](buildcharacter/02_AGENT_MASTER_v2.2.0_AMENDMENT.md) | Additive changes to existing master specifications; not standalone replacements |
| [Motion authority & profile selection](buildcharacter/MOTION_AUTHORITY.md) | Universal action semantics and conditional humanoid articulation, with single-owner root motion |
| [Spatial and ground contact](buildcharacter/04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md) | Grounding, spatial semantics and integration with environments |
| [Native 3D asset conversion](buildcharacter/TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md) | Source-faithful geometry, materials, hierarchy and supported animation in native Three.js source |
| [Three.js to GLB](buildcharacter/TSA_UNIVERSAL_THREEJS_TO_GLB_CONTRACT_v1.0.0.md) | Proposed GLB conversion and round-trip evidence requirements |
| [Cross-contract matrix](buildcharacter/05_CROSS_CONTRACT_MATRIX_AND_FINISH_LINE.md) | Responsibility alignment and acceptance criteria |

> **R2 motion routing:** [Universal motion v1.1.0](execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md) defines shared semantics for an adopted project. [Procedural humanoid v1.2](buildcharacter/profiles/HUMANOID_PROCEDURAL_ARTICULATION_PROFILE_v1.2.md) is a conditional reference, not a universal rig template. The previous Build Character path is a compatibility pointer to [Motion authority](buildcharacter/MOTION_AUTHORITY.md). Runtime conformance and specific profile adoption remain separate.

The v1.2 articulation profile applies only to a compatible, explicitly selected procedural humanoid rig. Quadrupeds, wheeled or block characters, and other non-humanoid designs use their own body-plan-appropriate articulation; they are not required to adopt humanoid joints.

### Native construction, not just an asset viewer

For work explicitly governed by the native 3D asset conversion contract, the supplied GLB, glTF or Blender asset is a build-time source. The intended deliverable is executable Three.js construction of the actual source geometry, materials, hierarchy and supported animation — not a viewer that simply loads the original model.

A viewer is a separate deliverable that must be explicitly selected and accurately labeled. Unsupported native conversion should be reported, not hidden behind a lookalike model or a silent fallback.

## Execution

Execution describes downstream production: films, games and interactive simulations. It consumes approved sources and declared character capabilities; it coordinates action/event cues, timing, motion policy, spatial integration, and evidence across the selected production domains.

### Film execution

The [Master Film Execution contract](execution/motionnadfilem/TSA_MASTER_FILM_EXECUTION_v2.0.0.md) supports idea-driven and source-driven HTML film production. The [Story Bible to Production contract](execution/motionnadfilem/TSA_STORY_BIBLE_TO_PRODUCTION_EXECUTION_CONTRACT_v1.1.0.md) addresses the handoff from pre-production to implementation.

~~~mermaid
flowchart LR
    A[Approved Pre-production] --> B[Shot Breakdown + Cues]
    B --> C[Scene and Character Integration]
    C --> D[Timing + Camera + Motion]
    D --> E[Audio / Subtitle / Effects as Required]
    E --> F[Runtime and Delivery Checks]
~~~

| Domain | Responsibilities |
| --- | --- |
| [Film & motion](execution/motionnadfilem/) | Story Bible handoff, breakdowns, action cues, timeline consistency, motion coordination, and film-specific acceptance |
| [Core handling](execution/corehandling/) | **Proposed** event, time/replay, and lifecycle coordination; activate only when explicitly selected or adopted |
| [Gameplay execution](execution/gameplayexecution/) | **Proposed** gameplay workflow, input/AI/physics ownership, and runtime quality gates |
| [Presentation handling](execution/presentationhandling/) | **Proposed** UI, audio/SFX/music, camera, materials, VFX, and environment guidance |
| [Reusable execution knowledge](execution/reuse/REUSE_AUTHORITY.md) | Routes HTML-film and math-film evidence conditionally; project-specific knowledge is not a universal default |

Gameplay and simulation are distinct from film execution: their runtime state may depend on input, AI and simulation ticks rather than a fixed shot timeline. Apply only contracts that are adopted or explicitly selected for a scoped trial.

## Modular production architecture

~~~mermaid
flowchart LR
    SB[Approved Story Bible and production brief] --> EX[EXVIDSkill /execution]
    SRC[Approved character source] --> BC[EXVIDSkill /buildcharacter]
    BC -->|Canonical asset and declared capabilities| EX
    EX -->|Action cues and integration requirements| SP[TSAVSkill /scene-production]
    SP --> CHOOSE{Choose provider by capability and delivery needs}
    CHOOSE -->|HTML backend when applicable| HTML[TSAVSkill /scene-prodhtml]
    CHOOSE -->|Optional visual engine| VS[VIDSOFT /vidsoft]
    HTML --> OUT[Requested production output]
    VS --> OUT
    SP --> OUT
    OUT --> EV[Validation evidence]
~~~

`/execution` consumes approved production intent and coordinates action/cue behavior with the declared domain owners. `/buildcharacter` owns reusable character identity and declared capabilities. TSAVSkill can provide scene implementation and runtime coordination; its `scene-prodhtml` backend applies only when selected for an HTML production. VIDSOFT is an optional visual engine, not a required EXVIDSkill dependency. Choose a provider/backend based on demonstrated capabilities and the delivery brief; the diagram describes responsibility routing, not a certified runtime connection.

| Component | Responsibility and boundary |
| --- | --- |
| EXVIDSkill — `/buildcharacter` | Canonical character identity, geometry, body plan, rig, articulation, declared motion/contact capabilities, and character-level evidence |
| EXVIDSkill — `/execution` | Approved production execution, action/event cues, timing coordination, character-capability consumption, spatial handoff, and evidence routing; not a competing renderer, camera controller, or scene orchestrator |
| TSAVSkill — `/scene-production` | Scene implementation and runtime coordination when separately available and selected |
| TSAVSkill — `/scene-prodhtml` | HTML backend when applicable and selected by TSAVSkill; not bundled, specified, or runtime-certified by EXVIDSkill |
| VIDSOFT — `/vidsoft` | Optional visual engine/provider for its demonstrated visual identity, environment/optics, and rendering roles |

The EXVIDSkill source does not establish repository URLs for these external skills, so none are linked here. It also does not define the `scene-prodhtml` contract; the row records the requested conditional ecosystem role, not an EXVIDSkill capability. TSAVSkill and VIDSOFT may be combined with EXVIDSkill only when selected interfaces and provider capabilities fit the project. EXVIDSkill includes no automatic external adapter or proof of interoperability. Some contracts are explicitly Three.js/HTML-oriented; do not force them onto an incompatible runtime. Establish one owner for each shared interface, camera, timeline, and lifecycle.

## Installation

### Prerequisites

- Git, to clone this repository.
- Python 3, using only the Python standard library for install and verify.
- An agent host for skill use. Copilot CLI is optional and is used below only for its documented native skill inventory.

### 1. Clone EXVIDSkill

~~~sh
git clone https://github.com/amritsalahudin69/exvidskill.git
cd exvidskill
~~~

### 2. Install both skills into a project

Run these commands from the EXVIDSkill repository root. The target project directory must already exist.

**Windows PowerShell**

~~~powershell
python -B tsa_tools/install_skills.py install --project-root "C:\path\to\your-project"
python -B tsa_tools/install_skills.py verify --project-root "C:\path\to\your-project"
~~~

**WSL / Linux**

~~~bash
python3 -B tsa_tools/install_skills.py install --project-root /path/to/your-project
python3 -B tsa_tools/install_skills.py verify --project-root /path/to/your-project
~~~

The installer copies the two complete sibling skill trees into the target project and verifies every file's SHA-256. It preserves relative links and unrelated skills. The exact destination is:

~~~text
your-project/
└── .github/
    └── skills/
        ├── buildcharacter/
        │   └── SKILL.md
        └── execution/
            └── SKILL.md
~~~

An identical existing pair is idempotent. A partial pair or a pair with different contents is blocked for review; the installer does not silently replace it. Do not install only one sibling or treat generated copies as canonical source. After reviewing a conflict, back up or resolve it explicitly before retrying. No global installation is required.

### 3. Verify native discovery

Start the agent host with the target project as its workspace, then use that host's native inventory. For Copilot CLI:

~~~powershell
copilot skill list --json
~~~

Confirm both skills resolve to project-local paths below `your-project/.github/skills/`. The installer verifies file packaging only; it reports native discovery as `NOT_TESTED`. If the host selects a global/incorrect source or does not discover the project pair, report that result. Use `/buildcharacter` or `/execution` only if the host actually exposes those skill aliases; otherwise invoke the skill by name in a normal prompt.

## Quick start

These are prompt examples, not evidence that a particular character or production has already been built. Use slash aliases only when the host exposes them.

### A. Character engineering

~~~text
Use /buildcharacter from the project-local EXVIDSkill installation.

Create an original character from this approved brief: [brief].
Declare its identity, body plan, geometry, rig hierarchy, articulation,
supported actions, root-motion owner, and spatial contact profile.
Select a humanoid articulation profile only if the rig is compatible
and the project explicitly adopts it; do not force humanoid anatomy.

Deliver reusable source, capabilities, limitations, and evidence.
~~~

### B. Execute an approved Story Bible

~~~text
Use /execution with the approved STORY_BIBLE.md, breakdown, cast,
and cue specifications.

Use approved canonical characters and their declared motion/contact APIs.
Coordinate action cues, timeline, and spatial handoff with the selected
scene-production and renderer owners. Preserve requested format and duration.

Report which source, runtime, visual, motion, and delivery checks ran.
Do not silently rebuild character assets or replace the production backend.
~~~

### C. Modular film production

~~~text
Use /execution and /buildcharacter with the approved Story Bible and
verified canonical character capabilities. If available and selected,
use /scene-production for scene implementation and /vidsoft as the
visual provider for its declared roles. Choose the compatible backend
from the production requirements; keep one owner per shared interface.
Do not claim runtime interoperability unless the exact combination is tested.
~~~

Example C describes role routing only; it does not claim that EXVIDSkill, TSAVSkill, and VIDSOFT have a certified runtime integration.

## Evidence-first production

EXVIDSkill contracts are intended to support targeted, reversible work:

1. Identify the approved source, contract revision and production requirements.
2. Inspect the relevant dependency cone and existing interfaces.
3. Classify the work as REUSE, EXTEND or BUILD.
4. Preserve canonical ownership and make the smallest reversible change.
5. Distinguish source/build, runtime, visual, motion/spatial and delivery evidence.
6. Report PASS, FAIL, PARTIAL, BLOCKED or NOT_TESTED as applicable.
7. Stop when a required source, interface, capability or acceptance condition is unresolved.

Status is part of the contract: ADOPTED / ACTIVE, PROPOSED / NOT ADOPTED, LOCKED / PROJECT-SPECIFIC, HISTORICAL / SUPERSEDED and REFERENCE / REUSABLE carry different authority. File placement does not promote a proposed document, and a duplicate does not automatically establish its canonical owner.

## Repository structure

~~~text
exvidskill/
├── buildcharacter/             # Skill entry point and character authority
│   ├── profiles/               # Conditional articulation profiles
│   └── ...                     # Identity, motion, spatial, conversion contracts
├── execution/                  # Skill entry point and execution routing
│   ├── corehandling/           # Events, time, replay, lifecycle
│   ├── gameplayexecution/      # Gameplay, AI, physics and quality gates
│   ├── motionnadfilem/         # Film, story, motion and cinematics
│   ├── presentationhandling/   # UI, audio, camera, VFX, materials
│   ├── reuse/                  # Scoped reusable contracts and evidence
│   └── ...                     # Governance and audit references
├── tsa_tools/
│   ├── install_skills.py     # Project-local install and byte verification
│   ├── validate_tsa.py       # Static contract validation
│   └── tests/
├── governance/               # Review-candidate provenance baseline
├── evidence/                 # Reconciliation and packaging reports
├── RECONCILIATION.md         # Current candidate status and open decisions
└── README.md
~~~

The directory spelling motionnadfilem is preserved to match the actual repository. No source paths have been renamed.

## Validation and project status

The supplied validation and installation scripts use Python's standard library. Run checks from the EXVIDSkill repository root:

~~~bash
python3 -B -m unittest discover -s tsa_tools/tests -p 'test_*.py' -v
python3 -B tsa_tools/validate_tsa.py
python3 -B tsa_tools/validate_tsa.py --format json
~~~

For targeted checks:

~~~bash
python3 -B tsa_tools/contract_validator.py --format json
python3 -B tsa_tools/duplicate_validator.py
python3 -B tsa_tools/validate_tsa.py --strict
python3 -B tsa_tools/check_provenance.py
~~~

| Check | Recorded evidence and status |
| --- | --- |
| R4 isolated tooling tests | PASS — 37/37 in the recorded Linux run; this tests the tools, not production behavior |
| R4 install and byte inventory | PASS — both sibling packages installed and verified in an isolated target; installer itself reports native discovery as `NOT_TESTED` |
| R4 contract/source comparison | 0 errors and 5 provenance warnings in the recorded package comparison; provenance baseline matched; strict mode still exits 1 |
| Integrated source validation transcript | 0 errors, 11 warnings, exit 0; strict mode exits 1. The 11 are 5 provenance warnings plus 6 version/drift/duplicate findings |
| Copilot CLI project-local discovery | PASS for `exvidskill-audit-r4/exvidskill` using Copilot CLI 1.0.129; native inventory returned `source=project` paths under `.github/skills/buildcharacter` and `.github/skills/execution`. The repository checkout root itself was not installed/discovered in that test |
| Other hosts, including AGY/Codex; runtime, visual, motion, export, and external-engine integration | NOT_TESTED |

The R4 report is a dated candidate record and still says host discovery was not tested during that audit. The later Copilot inventory check above is limited to the R4 nested test workspace; it does not certify other hosts or the repository checkout root. No Stable release is declared. No release tags or license file are present in this snapshot.

The five recorded provenance warnings remain visible and are not waived:

1. The v1.1.0 spatial contract references its unbundled v1.0.0 predecessor.
2. The native asset-to-Three.js contract references its unbundled v1.0.0 predecessor.
3. The historical R0 governance report references that same unbundled native-conversion predecessor.
4. The universal motion contract references its unbundled v1.0.0 predecessor.
5. The Story Bible execution contract refers to the external, unbundled `NUMBERBLOCKS_EP01_STORY_BIBLE.md`.

The other six findings in the integrated transcript concern filename/header version drift, different contents under the same motion-contract filename, and an exact duplicate Math Film contract. The source does not treat them as provenance waivers. See the [candidate provenance baseline](governance/provenance_baseline.json), [integrated findings](evidence/after-validation.txt), [R4 evidence](evidence/r4/R4_REPORT.md), [reconciliation record](RECONCILIATION.md), [R2 evidence](evidence/r2/R2_REPORT.md), and [R3 evidence](evidence/r3/R3_REPORT.md).

A passing tool test suite proves the validator's tested behavior, not that every production contract is reconciled. A structural pass does not prove runtime execution, motion quality, visual acceptance or delivery.

Findings and exit codes are documented in [tsa_tools/README.md](tsa_tools/README.md). See also the [governance reconciliation decision sheet](execution/TSA_R0_GOVERNANCE_RECONCILIATION.md); it records recommendations, not authorization to change source authority.

The following specifications remain **PROPOSED / NOT ADOPTED** and are not blanket production authority: the three `corehandling` contracts, three `gameplayexecution` contracts, and four `presentationhandling` contracts. The GLB export contract remains a draft for adoption; the NB Cinematic v3.1.0 document remains a proposed update requiring explicit adoption and verified integration. The humanoid v1.2 profile is conditional, not a universal requirement. Historical audits are provenance, not active instructions.

## Project philosophy

- **Preserve character identity:** canonical sources, geometry, and authored design remain authoritative.
- **Separate responsibilities:** character, motion engine, scene, environment, and visual provider have explicit owners.
- **Use reusable contracts where applicable:** honor backend-specific requirements instead of claiming universal renderer independence.
- **Validate with evidence:** distinguish source, runtime, visual, motion, spatial, and delivery results.
- **Reuse before rebuilding:** inspect existing sources and interfaces before choosing REUSE, EXTEND, or BUILD.
- **Fit anatomy to the character:** do not force humanoid rigs or a fixed articulation profile onto non-humanoid designs.
- **Avoid competing orchestration:** coordinate with the selected scene-production and visual backend rather than creating duplicate scene, camera, or timeline ownership.

## Documentation and maintenance

- [Character production master prompt](buildcharacter/MASTER%20PROMPT%20%E2%80%94%20REALISTIC%203D%20PRODUCTION.md)
- [Master Film Breakdown](execution/motionnadfilem/TSA_MASTER_FILM_BREAKDOWN_v1.0.0.md)
- [Master Film Execution](execution/motionnadfilem/TSA_MASTER_FILM_EXECUTION_v2.0.0.md)
- [Protocol audit](execution/TSA_PROTOCOL_FULL_AUDIT_REPORT.md)
- [Six-contract cross audit](execution/TSA_SIX_CONTRACT_CROSS_AUDIT.md)
- [Core handling cross-contract review](execution/COREHANDLING_CROSS_CONTRACT_REVIEW.md)
- [Python validator documentation](tsa_tools/README.md)

When adding or updating contracts, preserve adoption status and canonical ownership, record hashes, verify real references, and rerun the targeted tests. Do not automatically rename a contract, delete a synchronized copy, or promote proposed guidance because a validator reports a finding.

## License

No license file or license declaration was supplied in this snapshot. No open-source license is asserted.

---

<div align="center">

**EXVIDSkill — Build the character. Execute the production. Preserve the evidence.**

</div>
