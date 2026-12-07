# INVARIANT — The Hidden Laws of Computation

**A QSOL-IMC research laboratory and executable catalog of invariants.**

Discover what remains unchanged. Prove why. Exploit what no longer needs to be computed.

INVARIANT preserves mathematical identities, computational equivalences, conservation laws and structural contracts, together with their validity domains, counterexamples, provenance and reproducible evidence. [OPT](https://github.com/QSOLKCB/OPT) catalogues transferable optimization mechanisms; INVARIANT establishes when the underlying relationships are valid. Domain repositories retain implementation authority.

## Founding catalog

| ID | Name | Status |
| --- | --- | --- |
| [INV-001](invariants/INV-001.md) | Algebraic Baseline Equivalence | Derived scalar identity; reference tested; historical decoder evidence |
| [INV-002](invariants/INV-002.md) | Trace-Indexed Sign/CRC Reuse | Derived; reference tested |
| [INV-003](invariants/INV-003.md) | Cross-Call Deterministic Reuse | Conditional reference tested; historical key claim blocked |
| [INV-004](invariants/INV-004.md) | The Mirror Walk | Derived; reference tested; isolated donor comparison; signed-zero boundary |
| [INV-005](invariants/INV-005.md) | Monotonic Prefix Partition Refinement | Derived; reference tested; external source audit |

[Machine-readable catalog](CATALOG.json) · [Historical QEC provenance](archive/QEC/README.md) · [Methodology](METHODOLOGY.md) · [Roadmap](ROADMAP.md) · [Agent instructions](AGENTS.md).

## v1.0.0 candidate — THE INVARIANT CODEX

Native Bun verification covers the fixed computational workload across all five invariants; the original Python suite remains the independent oracle and Lean remains the formal gate. See [release qualification](docs/CODEX.md). No performance promotion or release tag is implied.

```sh
bun test ./bun-tests/codex.test.mjs
uv run --no-project python -m scripts.compare_runtimes --repeat 3
```

## Reproduce INV-001–005

Python 3.11+; no third-party packages or external repositories needed.

```sh
uv run --no-project python -m unittest discover -s tests -v
```

The references are intentionally not a decoder. INV-002 reproduces the historical 81-to-20 sign work count in a synthetic workload; INV-003 preserves the conditional reuse theorem but records [historical key counterexamples](archive/QEC/cache-key-audit.md). Neither establishes complete QEC parity, timing improvement or mathematical novelty. INV-004 establishes a reflection-based reduction of the independent Hadamard recurrence, with known probability symmetry, signed-zero counterexamples and inconclusive timing; the tracker renderer is not qualified. See [INV-004](invariants/INV-004.md) for the characterization and optional donor check. INV-005 applies exact prefix refinement to immutable byte cohorts, motivated by [jdupes](archive/jdupes/README.md); logical work counts are not measured disk I/O or runtime. No release is asserted by this branch.

## Optional formal models

[THE FORMALIST](proofs/README.md) introduces Lean 4 candidate proofs for all five invariants. The owner reported the complete 28-theorem kernel/dependency audit on the exact corrective source; [owner evidence](evidence/INV-GEN-005-owner.json) records its scope. Python remains dependency-free. Proof models do not establish concrete decoder, floating-point or filesystem correctness.

## Discover and falsify candidates

[THE HUNTER](docs/HUNTER.md) searches explicit finite-state tables and exact integer matrices for conservation, key relationships and operator symmetries. It retains counterexample witnesses and replayable SHA-256-bound receipts. Run the examples without Lean or external dependencies; a finite result never promotes itself to a catalog invariant.

## INVARIANT → OPT

[THE CONVERGENCE](docs/CONVERGENCE.md) maps the five invariant records to OPT, including two new bounded exact references. The offline [transfer manifest](transfer/CONVERGENCE.json) binds the reviewed source and target bytes; it does not grant production admission. The owner-reported complete Hunter regression and replay evidence is preserved separately.

**Correctness outranks speed.** Discover, falsify, derive, verify, then optimize.

Apache-2.0 for original repository work; source provenance and upstream licensing remain separate.
