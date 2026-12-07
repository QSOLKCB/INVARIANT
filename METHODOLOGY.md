# Research methodology

## What qualifies

An invariant is a precisely scoped property preserved under a stated transformation, evolution, or change of representation. An equivalence or necessary condition can also be catalogued, but must be identified as such rather than presented as a conservation law. A design requirement is not evidence that a system preserves it.

## Evidence dimensions

Record separately: (1) mathematical derivation or machine-checked proof; (2) independent finite reference tests; (3) historical donor evidence; (4) exact production parity; (5) performance characterization; (6) novelty/literature review. Use explicit unknown/not-run states. These dimensions are not interchangeable.

## Workflow

1. Discover: name the candidate, identify the transformation, pin source commit and file identities.
2. Falsify: seek boundary cases, invalid inputs, numerical failures and counterexamples to stronger claims.
3. Derive: write assumptions, proof steps and the exact conclusion. Identify where a proof is conditional on an implementation.
4. Verify: independent oracle, deterministic tests, reproducible commands and byte/value comparison as appropriate.
5. Characterize: count eliminated operations; if timing is claimed, measure full lifecycle with raw trials, environment and reference parity.
6. Assess novelty: distinguish a known identity newly applied in a codebase from a new mathematical result. Cite relevant prior work before asserting novelty.
7. Admit: owner review of bounded claims, immutable source references, test artifacts and limitations. Preserve rejected candidates and reasons; never reuse IDs.

## Record contract

Each record has a stable ID, name, class, statement, domain, derivation, counterexamples, source provenance, executable evidence (or explicit absence), application boundaries, and independent evidence status. Machine-checked proof is optional when appropriate but must never be implied by a prose derivation. Hashes establish content integrity, not producer authenticity.

Prefer exact references and independent tests; retain original artifacts and report contradictions without rewriting history.
