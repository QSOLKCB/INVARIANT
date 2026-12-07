# INV-GEN-005 — THE FORMALIST

Optional Lean 4 candidate model layer, pinned to leanprover/lean4:v4.33.1 (the same toolchain as OPT at inspection). Lean is not a dependency of the Python reference suite. No Mathlib, Lake project or package download is required after the pinned Lean installation.

**Qualification: owner-reported complete Lean audit.** The owner ran the corrective PR head be39abba973dd2dea89d6148459b2e17c1aed0f5 with Lean 4.33.1 and reported all 28 theorem dependency lines and the completion marker without errors. The merged proof blob matches that corrective source. The [owner transcript record](../evidence/INV-GEN-005-owner.json) distinguishes this from the original authoring environment, where Lean was unavailable; the original local receipt remains unchanged. Exit status was not separately printed. The audit concerns these exact formal models, not concrete implementations.

## Theorem coverage and explicit gaps

| Record | Model and exported results | Not proved |
| --- | --- | --- |
| INV-001 | Exact Int identity at rho=1; pointwise identical steps lift to all iterate counts | IEEE 754, exception flags, QEC decoder implementation |
| INV-002 | Fin-indexed pure transformation table, valid absolute tail index, observer equivalence, integer zero sign | Physical caching, CRC32 algorithm or numerical metrics |
| INV-003 | Key factorization implies sufficiency; conditional cached hit, validation model, flattening counterexample | Historical donor key correctness, Python serialization, mutable ownership, LRU implementation |
| INV-004 | Exact unnormalized integer coin anticommutes with quarter turn; pointwise reflection-compatible shift; sign commutation; inductive reconstruction; two-step sign periodicity | Concrete modular ring identities, normalization, binary64 rounding, signed zero, PCM, JS |
| INV-005 | Fixed-length finite byte functions; prefix equivalence, monotonicity, exact next-block refinement, full equality, irreversible exclusion, isolation counterexample | Python classifier implementation, I/O, stable filesystem snapshots, policies, measured speedup |

The model is an abstraction, not an extracted implementation or formal refinement proof. In INV-004 the reflection/shift identities are explicit hypotheses; the proof is for arbitrary position types satisfying them. The unnormalized integer coefficient family includes the unscaled Hadamard; the normalized real operator and its numerical realization are separate. INV-003 does not assume that the historical key is sufficient: the conditional theorem and a concrete negative example coexist.

## Reproduce

From the repository root, with [elan](https://github.com/leanprover/elan) already installed:

    elan toolchain install leanprover/lean4:v4.33.1
    lean --version
    lean proofs/Invariant.lean

The first command may require network access; it is an explicit owner action. Once installed, proof checking uses the local toolchain only. Successful execution must return zero and include:

    INVARIANT_FORMAL_AUDIT_COMPLETE theorems=28

The single source contains a named-export dependency audit: every listed name must be a theorem, and every reachable axiom must be among Lean's standard propext, Quot.sound, Classical.choice. The audit reports actual dependencies, not a claim that they are all used. No proof placeholders, user axioms, or native_decide are intended. Warnings are errors. This is an audit of the listed theorem exports and transitive dependencies, not an adversarial audit of every possible declaration or of the compiler itself. Keep the explicit list synchronized with new exports.

Record the exact commit, tree, toolchain version, source hash, exit status and full compiler output when qualification occurs:

    git rev-parse HEAD
    git rev-parse HEAD^{tree}
    sha256sum proofs/Invariant.lean lean-toolchain
    lean proofs/Invariant.lean

The existing Python suite remains independent:

    uv run --no-project python -m unittest discover -s tests -v

No hosted workflow, release or automatic promotion is introduced in this candidate.
