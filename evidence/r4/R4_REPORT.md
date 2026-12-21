# R4 — Native skill packaging candidate

**Baseline:** R3 candidate, owner-reported Windows run: 28/28 tests; zero errors, five provenance warnings; exact provenance baseline PASS.

**Scope:** Project-local packaging only. This does not install personal ChatGPT skills, register a remote service, or change production runtimes.

## Artifacts

- buildcharacter/SKILL.md and execution/SKILL.md are the two canonical portable entry points. The actual domain trees remain the canonical sources.
- The installation copies both complete sibling trees to the target's .github/skills directory; this preserves relative cross-domain links. There is no generated mirror in the source archive itself. The source checkout is also a valid installation target.
- Both entries use progressive reference selection, preserve adoption status, delegate external scene/visual authority, and require actual evidence. No new contract adoption or renderer migration is implied.
- The standard-library installer verifies full file inventories and SHA-256 values, blocks partial or divergent existing installations, and leaves unrelated project skills untouched. An existing exact pair is idempotent. Run in an exclusive local installation session; concurrent changes are unsupported.

## Validation

Linux isolated unit tests: 37/37 PASS, including nine new packaging tests. Source and installed contract validation match: 0 errors, 5 historical/external warnings; strict remains exit 1; exact provenance baseline PASS. Actual project-local copy/verify executed in a temporary target. Valid entry point frontmatter and all direct Markdown references verified by the installer. No source contract bytes changed from R3.

Native Copilot/AGY discovery and independent invocation: NOT_TESTED in this audit. No Copilot CLI available in the execution environment. Windows R4 installer/verification and host discovery are pending. No runtime or visual testing requested/performed; no claim of automatic agent adherence or universal engine integration.

## Host acceptance

Run install and verify with the target project root. In that project run the host-native skill inventory; require both names with actual project-local source paths. Then issue a read-only task asking the agent to invoke the named skills and identify roles, source paths, selected references and non-adopted contracts. File presence or manual reading alone is not discovery evidence. Save actual host output. Stop if an older/global duplicate is selected; do not overwrite it silently.
