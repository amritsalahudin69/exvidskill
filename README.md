# EXVIDSkill v1.0.0

**Build canonical characters. Execute approved production intent. Keep evidence scoped and honest.**

EXVIDSkill is a project-local skill package for character engineering and downstream production execution. Version 1.0.0 is the first canonical stable package, reconciled from the accepted PEO-08 candidate. No earlier canonical release tag or version was found in the repository history. The release includes contracts, reference Python capabilities, facial templates, and installation/validation tools; it is **not a complete animation engine or production renderer**.

## Independent skill responsibilities

| Skill | Owns | Does not own |
|---|---|---|
| `/buildcharacter` | Canonical character identity, geometry, body plan, rig/articulation, declared motion/contact capabilities, and character-level evidence | Story, shot timeline, camera, environment, scene implementation, or renderer |
| `/execution` | Approved action/cue behavior, caller-time sequencing, domain integration, and evidence routing around approved character interfaces | Rebuilding character identity, a competing scene/camera/clock/renderer, or silently promoting proposed contracts |
| Selected `/scene-production` provider | Scene implementation and any selected runtime coordination | Character capability authority |
| VIDSOFT, if selected | Its demonstrated visual identity, environment/optics, and rendering roles | Character source authority or unverified runtime integration |

`/buildcharacter` supplies reusable character interfaces; `/execution` consumes those interfaces while coordinating approved production intent. Scene placement, production timeline, camera, and visual production remain with the selected external owners. These are responsibility boundaries, not a claim of certified interoperability with TSAVSkill, scene-production, or VIDSOFT.

## Included executable and reference capabilities

| Component | Capability | Evidence boundary |
|---|---|---|
| `exvidskill_registry_candidate/` | Python standard-library registry, rig/capability resolver, reference local-transform adapter, action sequencing, context-local character state, and selective validation planner | Synthetic fixture coverage; only the reference `walk` action with `IN_PLACE` root motion is supported by the adapter. Capability resolution is declarative, not runtime verification. |
| `faceexpretion/` | Original HTML character references, accepted expression/vowel templates, and a baseline-14 browser demo | A separate visual reference implementation; not bound to Python core controls. Its demo loads Three.js from a CDN. |
| `buildcharacter/`, `execution/` | Canonical skills and their relative contract trees | Guidance/contracts, not an automatic character generator, scene runtime, animation engine, or renderer. |
| `tsa_tools/` | Project-local installer and standard-library contract/provenance validators | Installer verifies files; native host discovery requires a host inventory. Static checks do not prove runtime, visual, or production quality. |

The action adapter preserves the existing `IN_PLACE` root-motion limitation. Caller-supplied time drives sequencing and state evaluation; there is no independent animation clock. See [Known limitations](KNOWN_LIMITATIONS.md) before relying on any capability.

## Install into a project

Requires Python 3.10+ and an existing target project directory. Run from the extracted EXVIDSkill v1.0.0 root.

**Windows PowerShell**

```powershell
python -B tsa_tools\install_skills.py install --project-root "C:\path\to\your-project"
python -B tsa_tools\install_skills.py verify --project-root "C:\path\to\your-project"
```

**Linux / WSL**

```bash
python3 -B tsa_tools/install_skills.py install --project-root /path/to/your-project
python3 -B tsa_tools/install_skills.py verify --project-root /path/to/your-project
```

The installer places both skill trees under `your-project/.github/skills/` and the Python core plus `faceexpretion/` at the project root. Matching pre-existing core/reference folders are preserved. Partial skill pairs or divergent existing content are blocked rather than overwritten. See [Migration](MIGRATION.md) before replacing an earlier candidate installation.

Start the host with the target project as its workspace and verify its native inventory. For Copilot CLI:

```powershell
copilot skill list --json
```

Require `buildcharacter` and `execution` to report project-local sources below `.github/skills/`. The installer does not claim native discovery. Do not rely on a global installation as evidence.

## Quick start

For character-level work:

```text
Use /buildcharacter from the project-local EXVIDSkill installation.
Inspect the approved character source and relevant motion/spatial contracts.
Declare supported and unsupported capabilities with their evidence.
Preserve canonical identity and hand off only verified interfaces.
```

For downstream execution:

```text
Use /execution with the approved brief, action cues, and canonical character.
Use caller-owned time and the character's declared motion/contact interfaces.
Coordinate scene, camera, timeline, and visual-provider ownership explicitly.
Report source, runtime, visual, motion/spatial, and delivery status separately.
```

For the executable core API and its commands, see `exvidskill_registry_candidate/README.md`. These examples do not assert that a particular character, scene, or production has been built.

## Validation

From the package root:

```powershell
python -B -m unittest discover -s exvidskill_registry_candidate\tests -v
python -B exvidskill_registry_candidate\examples\peo08_execution_proof.py
python -B -m unittest discover -s tsa_tools\tests -p "test_*.py" -v
python -B tsa_tools\validate_tsa.py
python -B tsa_tools\check_provenance.py
```

The Python tests cover the reference core and tooling only. Contract validation retains historical/external provenance warnings; strict validation is expected to remain nonzero while those warnings and adoption decisions remain unresolved. The original R2–R4 reports under `evidence/` are historical evidence, not current host-discovery claims.

## Adoption, provenance, and release files

- The humanoid articulation profile v1.2 is conditional and is not required for every character.
- Proposed event/time/lifecycle, gameplay, and presentation contracts remain **PROPOSED / NOT ADOPTED** unless a project explicitly adopts a scoped portion.
- The GLB export contract remains draft guidance; it is not blanket approval or proof of round-trip interoperability.
- The provenance baseline and accepted PEO-08 package manifest are retained under `governance/`. Their warnings are not waived by this release.
- [Changelog](CHANGELOG.md), [Migration](MIGRATION.md), [Known limitations](KNOWN_LIMITATIONS.md), [release state](governance/RELEASE_STATE.md), and [release manifest](RELEASE_MANIFEST.json) describe this package.

The repository snapshot supplies no license file or license declaration; no open-source license is asserted.
