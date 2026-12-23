# EXVIDSkill executable candidate

This is a renderer-independent Python candidate core, not a production runtime.
It uses Python 3.10+ and the standard library only.

## Run from the package root

```powershell
python -B exvidskill_registry_candidate\registry_cli.py --help
python -B -m unittest discover -s exvidskill_registry_candidate\tests -v
python -B exvidskill_registry_candidate\examples\peo08_execution_proof.py
```

The CLI stores registry data under the selected project root's `.exvidskill`
directory. `--project-root` selects the project to mutate; it does not change
the candidate source. The APIs are exported by
`exvidskill_registry_candidate/exvidskill_registry/__init__.py`.

## Capability boundaries

- `CharacterRegistry` records and reuses source identity and revisions; it
  does not inspect or construct geometry.
- `RigCapabilityStore` and `CapabilityResolver` validate declared, hash-bound
  profiles and action capability.
- `ReferenceLocalTransformAdapter` evaluates only the included reference
  `walk` action with `IN_PLACE` root motion, using caller-supplied time.
- `ActionSequenceResolver` and `CharacterExecutionState` resolve caller-time
  cues and isolated per-instance transient state.
- `SelectiveValidationPlanner` selects existing validation targets and
  classifies supplied evidence. It does not execute tests, authenticate
  evidence artifacts, or infer PASS.
- Facial expression and vowel templates are the separate reference HTML/JS
  implementation under `faceexpretion/`; they are not connected to the
  Python adapter. The browser demo requires the original page's Three.js CDN
  imports. The Python core itself has no renderer dependency.

Synthetic fixtures prove the Python core only. The baseline-14 HTML demo proves
its own browser-side controls only. No local-pose-to-Three.js adapter is
included, so do not claim that core motion or facial results drive that page.

## Native project skill discovery

From the EXVIDSkill repository root, install the two sibling skills and their
local reference payload into an existing project:

```powershell
python -B tsa_tools\install_skills.py install --project-root C:\path\to\project
python -B tsa_tools\install_skills.py verify --project-root C:\path\to\project
```

The installer places the skills under `.github/skills/`, and this core plus
`faceexpretion/` at the project root. Start the agent host with that project
as its workspace and use the host's native inventory to verify project-local
discovery. The installer reports file integrity only; it does not claim host
discovery. No personal/global EXVIDSkill installation is required.
