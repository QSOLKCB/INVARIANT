# INV-GEN-007 — THE CONVERGENCE

INVARIANT establishes scoped mathematical relationships; OPT implements reusable work-reduction patterns. Neither source proof nor reference parity authorizes a production speedup claim.

| Source | Target | Decision |
| --- | --- | --- |
| INV-001 | OPT-INV-001 | Existing frozen mechanism; exact parameter identity, not approximate equality |
| INV-002 | OPT-FAN-001 | Existing shared materialization; immutable indexed input; retain narrow-window negative result |
| INV-003 | OPT-ID-001 | Existing semantic identity; preserve type, framing, validation and isolation; historical QEC key claim remains blocked |
| INV-004 | OPT-INV-003 | New exact integer symmetry reconstruction reference; no signed-zero/PCM claim |
| INV-005 | OPT-INV-004 | New exact prefix refinement reference; no live filesystem or action eligibility claim |

See [OPT transfer PR #15](https://github.com/QSOLKCB/OPT/pull/15), [pinned target source assessment](https://github.com/QSOLKCB/OPT/blob/c01ba77281306046d737136095f7a7671c3d7340/sources/INVARIANT-CONVERGENCE.md) and [machine-readable bindings](../transfer/CONVERGENCE.json). The source commit is the owner-validated Hunter merge a9ab64ac2a4c9cf7eb4d94587f992e89cdf4ad25; the target commit is the proposed OPT transfer c01ba77281306046d737136095f7a7671c3d7340. The existing 28 Lean theorem definitions and their toolchain are unchanged. OPT's original frozen proof boundary is not expanded. The three existing OPT records are cross-referenced without modifying their historical claims. New records are implemented references, not universal optimizations.

## Offline integrity gate

With ordinary local Git checkouts of both repositories (no runtime import between projects), run from INVARIANT:

    uv run --no-project python -m scripts.check_convergence --opt-root "$HOME/OPT"

The checker verifies each pinned commit/tree, requires the pinned commit to be an ancestor of the respective local HEAD, and matches the selected pinned Git blobs and working-tree bytes. Expected marker:

    CONVERGENCE_BINDINGS_VERIFIED source_files=14 target_files=9

This is a selected-file integrity and ancestry check on trusted, quiescent local checkouts and a reviewed manifest. It is not authentication, a concurrent filesystem snapshot, an audit of every changed file or a performance/admission certificate. The check intentionally rejects rewritten/squashed target history or changed bound files until the manifest is independently re-reviewed. Review/merge OPT #15 using a merge commit (or check out its exact head) before running this gate. An unrelated local edit outside the bound files is not checked; inspect both working trees separately.

## Qualification

In INVARIANT: uv run --no-project python -m unittest discover -s tests -v (expected 35), lean proofs/Invariant.lean (expected 28), and both Hunter example receipt replays. In OPT: uv run --no-project python scripts/check_catalog.py (expected 33 records, five frozen), uv run --no-project python -m unittest discover -s tests -v, and the existing Lean workflow or its documented local commands if desired.

Four new integrity checker tests passed in isolated temporary Git repositories, and four OPT adaptation tests passed separately. Source/test hashes were verified against the committed candidate files. The full two-repository suites, cross-checkout CLI and OPT catalog gate were not run locally because direct GitHub access from the runtime was unavailable. Lean was not rerun here. The owner must qualify both exact checkouts. See [local evidence](../evidence/INV-GEN-007-local.json).

## Production admission remains separate

Require a named target and complete semantic contract, valid invariant hypotheses, independently checked exact observables (including errors/effects), resource bounds, full-lifecycle benchmark, retained losing samples, and a fallback/rollback plan. A surviving Hunter hypothesis, a hash, a model proof or a reduced operation count cannot alone admit a target optimization. No production application, donor modification, automatic release or new invariant ID is authorized by this phase.
