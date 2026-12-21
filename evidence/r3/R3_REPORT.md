# R3 — Cross-contract reconciliation and canonical governance

**Status:** Candidate static/recorded provenance baseline PASS; strict FAIL; no Stable release or runtime validation.

Baseline: R2 candidate. On 2026-12-21 the owner reported Windows PowerShell 5.1 tests 22/22 PASS with 0 errors and 9 warnings, matching the R2 Linux evidence.

## Candidate distribution decisions

- Math Film Evidence-to-Reuse is canonical at execution/reuse/TSA_MATH_FILM_EVIDENCE_TO_REUSE_QUALITY_GATE_CONTRACT_v1.1.0.md. Its two original identical copies (SHA-256 a6001468c08c567b3f69aed86659ab1ee0a43dbd6575a21d1f7bff2402484782) are replaced at their old paths by distinct direct compatibility pointers. The canonical source bytes are unchanged. The master prompt refers to it only for explicitly applicable math-film work.
- NB Math Motion Cinematic is stored as execution/reuse/TSA_NB_CHARACTER_MATH_MOTION_CINEMATIC_CONTRACT_v3.1.0.md, matching its declared revision. The old v1.0.0 filename is a direct compatibility pointer. Original bytes and PROPOSED status are unchanged; it does not supersede the adopted v3.0.0 until explicit approval and verified integration. Existing references to the old path remain resolvable, but are not approval.
- R2 motion authority and both preserved motion texts are unchanged. These decisions relocate reference sources, not runtime behavior or project adoption.
- R0/R1/R2 evidence remains unchanged. The draft GLB and native/spatial compatibility decision is still conditional on actual adopted project binding, not inferred from filename.
- See execution/reuse/REUSE_AUTHORITY.md for routing.

## Provenance policy

The five remaining warnings identify external or historical targets not supplied in the snapshot. They stay visible in normal and strict validation. No predecessor or external Story Bible is fabricated. governance/provenance_baseline.json records the exact finding, reason and source digest (UTF-8 with universal newline normalization only). tsa_tools/check_provenance.py rejects unexpected or stale findings, source drift, duplicate ledger entries, and any attempted waiver of errors or active version/duplicate drift. This is a candidate baseline consistency check, not approval to release; final approval of this policy is reserved for R5. Strict mode is unchanged.

## Validation

- R2: 22 tests, 9 warnings; R3: 28 tests, 5 warnings, zero errors.
- Standard integrated validator exits 0; strict exits 1; exact provenance baseline check exits 0.
- Source byte preservation, direct pointer targets and README links checked.
- Windows R3, native discovery, runtime, visual and motion validation NOT_TESTED by this audit.

No file was deleted; original locations retain pointers. No new adoption, source skill wrapper, runtime change or Git push. R4 may implement skill packaging against the candidate routes while preserving proposed/conditional status.
