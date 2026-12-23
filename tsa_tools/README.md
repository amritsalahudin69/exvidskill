# TSA Python tooling

This directory provides deterministic, standard-library Python validators for the `buildcharacter/` and `execution/` contract roots, plus an installer for the sibling skills and their project-local reference payload.

## Tools

- `contract_validator.py`: discovers nested Markdown contracts; checks recognizable metadata, filename/header versions, empty documents, and explicit Markdown/file references.
- `duplicate_validator.py`: detects exact SHA-256 duplicate Markdown content.
- `validate_tsa.py`: integrated runner for the contract and duplicate checks plus required production-root checks.
- `install_skills.py`: installs and verifies both project-local skills, the Python reference core, and facial reference assets.
- `common.py`: shared discovery, metadata, hashing, path, and report helpers.
- `tests/test_tsa_tools.py`: isolated positive and negative fixtures.

## Execution

Run from the repository directory:

```bash
python3 tsa_tools/contract_validator.py
python3 tsa_tools/duplicate_validator.py
python3 tsa_tools/validate_tsa.py
python3 -m unittest discover -s tsa_tools/tests -p 'test_*.py' -v
python3 -m compileall -q tsa_tools
```

Install both skills and their local reference payload into an existing project:

```bash
python3 -B tsa_tools/install_skills.py install --project-root /path/to/project
python3 -B tsa_tools/install_skills.py verify --project-root /path/to/project
```

The installer places the two skill trees under `.github/skills/`, and the
`exvidskill_registry_candidate/` and `faceexpretion/` payloads at the target
project root. An identical complete install is idempotent. Partial skill
pairs, redirected paths, or divergent existing payloads are blocked; unrelated
skills are preserved. The verifier reports byte integrity only and leaves
native host discovery as `NOT_TESTED`.

A custom repository root can be supplied as the first argument:

```bash
python3 tsa_tools/validate_tsa.py /path/to/TSA/protocol
python3 tsa_tools/validate_tsa.py --format json
python3 tsa_tools/duplicate_validator.py --strict
```

## Findings and exit codes

- `ERROR`: a malformed/empty contract or broken resolvable reference that needs correction.
- `WARNING`: filename/header version drift, exact duplicates, cross-domain same-filename content drift, missing historical predecessors and explicitly identified external provenance. Historical recommendations remain visible; active missing companions remain errors.
- Contract Validator and Integrated Validator: exit `1` for errors; exit `0` when only warnings or no findings exist.
- `validate_tsa.py --strict` and `duplicate_validator.py --strict`: exit `1` for any finding/duplicate respectively.
- JSON output is available with `--format json`.

The validators do not rename, move, delete, edit, adopt, or supersede source contracts. Warning-only structural results are not governance acceptance. The R0 historical recommendation exception is limited to its exact obsolete reference and recommendation context; other broken references remain errors.

## Adding contracts

Place new Markdown contracts under `buildcharacter/` or `execution/`; nested directories are discovered recursively. Use recognizable headers such as `**Version:** 1.0.0`, `**Status:** ...`, and optionally `**Contract ID:** ...`. Filename versions should match the header unless the mismatch is a deliberate compatibility alias documented in the contract or audit.

Relative Markdown references should use real paths. Proposed companions are not upgraded merely by being present.

## Limitations

Semantic contradiction, runtime readiness, and visual correctness require human review and cannot be inferred safely from text. Historical audit reports are report data, not active adoption decisions. Proposed, locked, historical, and reusable statuses are preserved as source evidence.

## R2 navigation-only compatibility pointers

A compatibility pointer has a strict five-line metadata/title format with an existing non-pointer Markdown routing target inside the discovered production roots. It contains no production rules. Valid pointers are excluded from cross-domain contract-content drift comparisons; missing targets, chained pointers and additional rule text are errors. Other same-filename contracts remain subject to drift detection.

## R3 recorded provenance

Run `python tsa_tools/check_provenance.py` to validate the review-candidate ledger in governance/provenance_baseline.json. Only exact historical/external warnings with matching normalized source hashes are eligible. New, stale or ineligible findings fail. The normal and strict checks remain independent; a baseline match never grants release or contract adoption.
