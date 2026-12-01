# TSA Python tooling

This directory provides deterministic, standard-library Python validators for the `buildcharacter/` and `execution/` contract roots.

## Tools

- `contract_validator.py`: discovers nested Markdown contracts; checks recognizable metadata, filename/header versions, empty documents, and explicit Markdown/file references.
- `duplicate_validator.py`: detects exact SHA-256 duplicate Markdown content.
- `validate_tsa.py`: integrated runner for the contract and duplicate checks plus required production-root checks.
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

A custom repository root can be supplied as the first argument:

```bash
python3 tsa_tools/validate_tsa.py /path/to/TSA/protocol
python3 tsa_tools/validate_tsa.py --format json
python3 tsa_tools/duplicate_validator.py --strict
```

## Findings and exit codes

- `ERROR`: a malformed/empty contract or broken resolvable reference that needs correction.
- `WARNING`: filename/header version drift or exact duplicate content requiring governance review.
- Contract Validator and Integrated Validator: exit `1` for errors; exit `0` when only warnings or no findings exist.
- `validate_tsa.py --strict` and `duplicate_validator.py --strict`: exit `1` for any finding/duplicate respectively.
- JSON output is available with `--format json`.

The validators do not rename, move, delete, edit, adopt, or supersede source contracts.

## Adding contracts

Place new Markdown contracts under `buildcharacter/` or `execution/`; nested directories are discovered recursively. Use recognizable headers such as `**Version:** 1.0.0`, `**Status:** ...`, and optionally `**Contract ID:** ...`. Filename versions should match the header unless the mismatch is a deliberate compatibility alias documented in the contract or audit.

Relative Markdown references should use real paths. Proposed companions are not upgraded merely by being present.

## Limitations

Semantic contradiction, runtime readiness, and visual correctness require human review and cannot be inferred safely from text. Historical audit reports are report data, not active adoption decisions. Proposed, locked, historical, and reusable statuses are preserved as source evidence.
