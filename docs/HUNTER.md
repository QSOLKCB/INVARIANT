# INV-GEN-006 — THE HUNTER

A bounded, offline candidate discovery and falsification toolkit. It searches declared finite models, not arbitrary repositories or executable user expressions. A researcher must first extract a model and justify its correspondence to the donor. Surviving a finite search does not establish a general theorem, a production optimization, or novelty. Nothing in the Hunter automatically admits a new catalog record.

## Run

Python 3.11+, standard library only, from the repository root:

    uv run --no-project python -m hunter hunt examples/hunt-finite.json > /tmp/hunt-finite.json
    uv run --no-project python -m hunter verify /tmp/hunt-finite.json
    uv run --no-project python -m hunter hunt examples/hunt-matrices.json > /tmp/hunt-matrices.json
    uv run --no-project python -m hunter verify /tmp/hunt-matrices.json

The CLI accepts a local JSON path or - for stdin. It writes results to stdout, diagnostics to stderr, exits 2 on invalid inputs or replay mismatch. It does not load modules named by the input, execute expressions, write files, access the network or install dependencies.

## Finite-state model

See [finite example](../examples/hunt-finite.json). State indices are 0 through N-1. The next table specifies one total deterministic transition T. Each named observation is a table of exact integers. Each named map is an explicit permutation S of the state indices. Target is the name of an observation F. Hunter enumerates:

| Hypothesis | Condition checked |
| --- | --- |
| conserved:O | O(T(i)) = O(i) |
| sufficient_key:O | O(i) = O(j) implies F(i) = F(j) |
| necessary_discriminator:O | F(i) = F(j) implies O(i) = O(j) |
| commutes:S | T(S(i)) = S(T(i)) |
| invariant:S:O | O(S(i)) = O(i) |
| anti_invariant:S:O | O(S(i)) = -O(i) |

The two implication searches use the first representative of each key class. Equality with that representative implies equality of any two class members. They report actual representative comparisons, distinct keys and singleton keys; the zero-comparison case is vacuous and not evidence of useful reuse. Singleton necessary-discriminator buckets suggest possible comparison elimination only when the target really represents exact semantic equality and all relevant identities are present. No timings or actual work elimination are claimed.

## Matrix model

See [matrix example](../examples/hunt-matrices.json). Every pair of distinct named equal-dimension square integer matrices A and B is tested for AB = BA and AB = -BA. Products use exact Python integers. An entry witness identifies row and column, left value and signed right value. This searches concrete supplied operators, not all symbolic coefficient families. Zero matrices may satisfy both identities; count and inspect trivial cases before considering promotion. The example recovers the Mirror Walk coin/quarter-turn anticommutation for a specific integer coin.

## Bounds and determinism

Input schema is invariant.hunt.v1. Extra/missing fields, duplicate JSON keys, floats, NaN, booleans in integer fields, invalid UTF-8, malformed dimensions and out-of-domain values are rejected. Names are ASCII identifiers of 1–32 characters. Maximums: 256 states, 16 observations, 16 maps, 16 matrices of dimension 8, integer entries of absolute magnitude at most 1,000,000; CLI input at most 1 MiB. Finite mode admits 1–256 states and at least one observation; matrix mode needs at least two operators.

Finite search has at most 576 hypotheses and 147,424 counted equality comparisons. Matrix search has at most 240 hypotheses and 15,360 entry comparisons, in addition to exact matrix product computation. Counts exclude Python overhead, hashing, key construction and validation. Each search scans its complete admitted domain and retains the first counterexample in deterministic index order, not every counterexample. No random seed or sampling required. The Python API expects ordinary immutable-for-call JSON data and trusted local execution.

## Receipts and research workflow

Receipt schema invariant.hunt.receipt.v1 embeds a normalized copy of the complete input, SHA-256 of the input, SHA-256 of the exact engine source, results, count totals and SHA-256 of the payload excluding the receipt hash. Canonical encoding is the documented Python sorted-key compact ASCII JSON for this restricted integer/string domain, not a claim of general RFC 8785 compliance. There are no timestamps. Verification independently re-executes the search using the current engine and compares the complete canonical receipt, rejecting even a rehashed false result. A receipt is integrity/replay evidence, not an authenticity signature or proof of a donor extraction.

Only two result statuses exist: holds_on_domain and refuted. A negative result carries a concrete witness. Archive both. Before admission, identify the exact mathematical statement, prove its generality or keep its finite domain, pin the donor commit and source, retain limitations and independently test the application. A formalization candidate can use the existing [Lean models](../proofs/README.md); this tool does not synthesize Lean source or invoke arbitrary solvers.

## Executed evidence

See [local receipt](../evidence/INV-GEN-006-local.json). Seven Hunter tests passed locally, including 1,728 finite model cases against independent all-pairs/transition oracles, 81 integer matrix cases against closed-form conditions, maximum finite budget, invalid inputs, deterministic replay and tampering, and subprocess CLI checks. The inherited Python files are unchanged. Full merged-suite and Lean reruns were unavailable in the authoring runtime; owner should run both before merging. No new invariant ID, external repo modification or automatic release.
