# INVARIANT — The Hidden Laws of Computation

**A QSOL-IMC research laboratory and executable catalog of invariants.**

Discover what remains unchanged. Prove why. Exploit what no longer needs to be computed.

INVARIANT preserves mathematical identities, computational equivalences, conservation laws and structural contracts, together with their validity domains, counterexamples, provenance and reproducible evidence. [OPT](https://github.com/QSOLKCB/OPT) catalogues transferable optimization mechanisms; INVARIANT establishes when the underlying relationships are valid. Domain repositories retain implementation authority.

## Founding catalog

| ID | Name | Status |
| --- | --- | --- |
| [INV-001](invariants/INV-001.md) | Algebraic Baseline Equivalence | Derived scalar identity; reference tested; historical decoder evidence |
| INV-002 | Trace-Indexed Sign/CRC Reuse | Historical, pending reconstruction |
| INV-003 | Cross-Call Deterministic Reuse | Historical, pending reconstruction |
| INV-004 | The Mirror Walk | Candidate, pending independent qualification |

[Machine-readable catalog](CATALOG.json) · [Historical QEC provenance](archive/QEC/README.md) · [Methodology](METHODOLOGY.md) · [Roadmap](ROADMAP.md) · [Agent instructions](AGENTS.md).

## Reproduce INV-001

Python 3.11+; no third-party packages or external repositories needed.

```sh
uv run --no-project python -m unittest discover -s tests -v
```

The reference is intentionally not a decoder. Its bitwise scalar checks do not establish complete QEC parity, performance or mathematical novelty. No release is asserted by this branch.

**Correctness outranks speed.** Discover, falsify, derive, verify, then optimize.

Apache-2.0 for original repository work; source provenance and upstream licensing remain separate.
