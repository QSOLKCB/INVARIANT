# Agent instructions

- Read README.md, METHODOLOGY.md, ROADMAP.md, CATALOG.json and the relevant record before work.
- Preserve immutable catalog IDs, original source identifiers, pinned commits and negative results. Do not silently resolve conflicting historical names.
- State the exact domain, observable contract, assumptions and counterexamples. Separate mathematical derivation, executable tests, donor evidence, production parity, performance and novelty.
- Never promote a candidate based solely on a passing finite sweep. Tests are evidence, not universal proofs. Never fabricate execution receipts.
- Prefer Python 3.11+ standard library, uv run --no-project, explicit versions and offline execution. Add dependencies only with a documented need.
- Keep donor code read-only unless explicitly authorized; do not import upstream implementations without license review.
- Use exact binary encodings for bitwise claims, including signed zero; distinguish value equality from byte equality.
- Run the complete local suite; report exact commands, observed results and unexecuted checks. Retain failed cases and do not weaken gates.
- Submit bounded changes for owner review; no automatic merge, release or tag.

- Generation I release gate: use native Bun tests for the bounded computational lane; retain the complete Python oracle, Lean audit and cross-repository checks. Require measured cross-runtime parity before reporting speedup. No automatic tag or release.
