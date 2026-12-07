# INV-GEN-008 — THE INVARIANT CODEX

Version 1.0.0 candidate; owner approval and immutable release tagging remain separate. Seven preceding milestones are merged. The owner reported 35 INVARIANT Python tests, 28 Lean theorem audits, 173 OPT tests, 33 OPT records (five frozen) and the 14+9-file convergence gate on the exact merged trees. See [owner evidence](../evidence/INV-GEN-007-owner.json). Historical local receipts and negative results remain unchanged. No new invariant ID or production claim.

## BUN-001 — Native verification

Install Bun independently (no npm or Node required). Record the actual Bun version; no version was locally qualified by the author. Python 3.11+ with uv and pinned Lean 4.33.1 remain independent mandatory qualification lanes. Bun is the fast computational test entrypoint, not a Python interpreter. Native ES modules implement a bounded scalar/trace/cache/walk/partition workload. They do not replace the Python public API, Hunter CLI, Git checker or Lean proofs. JS numbers cannot distinguish Python float from int; use explicitly typed BigInts for integer correction rows and canonical decimal strings for digest output. Immutable hex byte snapshots differ from Python bytes. JS input admission is a bounded lane-specific contract, not full Python API equivalence.

    bun --version
    bun test ./bun-tests/codex.test.mjs
    uv run --no-project python -m unittest discover -s tests -v
    uv run --no-project python -m scripts.compare_runtimes --repeat 3

Six native tests, 44 Python tests (35 inherited + 4 catalog mutation checks + 5 timeout evidence checks), and six digest streams are expected. The fixed workload covers 115 scalar cases, 1,703 trace/window cases, 13 cache invocations, 15,934 float walk states (separate bit encodings for full and reduced, not a claim of their bitwise equality), 792 exact integer walk states, and 8,404 byte partition cases including the duplicate cohort. Each runtime independently evaluates its own implementation, normalizes only the documented types and hashes the same ordered JSON line stream. Python retains all earlier invalid-domain and negative tests. Cross-runtime digest equality is a finite workload check, not a universal proof. The compare command alternates process order, includes startup and serialization/hash costs, retains raw times and outputs including failure, and requires parity for every sample. No speedup or Bun version is claimed until executed; these are workload times, not Python-versus-Bun interpreter benchmarks.

## Catalog and release gate

    uv run --no-project python -m scripts.check_codex
    lean proofs/Invariant.lean
    uv run --no-project python -m scripts.qualify_codex --opt-root "$HOME/OPT" --receipt "$HOME/invariant-v1.0.0-qualification.json" --repeat 3

Run from a clean checkout containing the reviewed PR commit, with OPT at its owner-tested merged tree. No network, package install, tag or publication is performed. The gate freezes all earlier tracked files except README, AGENTS and CATALOG, verifies historical source hashes and catalog changes, replays both Hunter receipts, runs both runtimes, Lean, OPT catalog/focused references, and the cross-repo checker. The previous full 173-test OPT execution is preserved rather than rerun by default; exact OPT tree identity is required. The receipt is external, exclusive-create and owner-private, with actual tool versions, both Git identities, tracked-file SHA-256 inventory, gate logs, outcomes and elapsed times. A failed gate stops subsequent gates; normal failures retain a receipt. Timeout rows include an explicit outcome, the timeout duration, a null exit code, available partial stdout/stderr and exact Base64 copies of byte streams; elapsed time and previous successful rows remain recorded. The runtime comparison also retains timed-out version probes and does not publish medians for an incomplete comparison. A kill or power loss can leave an incomplete receipt; missing or incomplete receipts never qualify. A quiescent trusted checkout is assumed, not a concurrent filesystem or adversarial producer. Receipt SHA-256 binds the sorted compact JSON payload excluding its own hash, not authenticity. The final marker is INVARIANT_CODEX_QUALIFIED only after every gate exits successfully and checkout snapshots match.

## Qualification boundary

Authoring runtime could not resolve github.com directly and lacks Bun and Lean. The native lane, new Python integration tests and full release gate have not been executed there. Owner verification is required; the candidate remains a draft until then. No mandatory third-party packages, no Node/npm runtime, no changes to historical Python/Lean sources, no OPT write. No automatic release or production promotion.
