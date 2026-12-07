# Getting started — INVARIANT v1.0.0

[Back to INVARIANT](README.md) · [Released source and notes](https://github.com/QSOLKCB/INVARIANT/releases/tag/v1.0.0) · [Catalog](CATALOG.json)

This guide accompanies the published **THE INVARIANT CODEX**. It lives in the post-release documentation on the default branch; the original v1.0.0 tag is unchanged. Keep this guide open while reproducing the tagged source. Commands use a Bash-compatible shell on Linux and run from the INVARIANT repository root unless explicitly stated.

## 1. Install tools and clone

| Tool | Requirement / qualified version | Needed for |
| --- | --- | --- |
| [Git](https://git-scm.com/) | Full repository history | Source and provenance checks |
| [uv](https://docs.astral.sh/uv/) | Installed and on PATH | Python execution without a project environment |
| [Python](https://www.python.org/) | 3.11+; release measured with 3.13.14 | Independent oracle and qualification tools |
| [Bun](https://bun.sh/) | Release measured with 1.4.5 | Native verification and runtime comparison |
| [elan / Lean](https://github.com/leanprover/elan) | Lean 4.33.1, pinned by `lean-toolchain` | Formal audit |
| [OPT](https://github.com/QSOLKCB/OPT) | Exact qualified snapshot (section 7) | Full cross-repository release gate |

Install the runtimes using their official installation instructions. Cloning and initial toolchain installation may require network access. Once the repositories and tools are present, the local validation commands do not require an external service, Python third-party packages, npm install, Node.js, Mathlib, Docker or a database.

Clone the repository:

```bash
git clone https://github.com/QSOLKCB/INVARIANT.git
cd INVARIANT
git checkout v1.0.0
```

A detached HEAD is normal for a release tag. Do not use a shallow clone or a source ZIP for the history-dependent catalog/convergence checks. For an existing clone, fetch tags and switch to the released source only after preserving any local edits:

```bash
git fetch origin --tags
git switch --detach v1.0.0
```

Confirm the exact release:

```bash
git rev-parse HEAD
git rev-parse HEAD^{tree}
git status --short
```

Expected (the status output should be empty):

```text
226899b0745d7e052647ec87baf8501feeaefe56
948f5f1c257ec4fa45996b5a10ed5fca188c715f
```

If the pinned Lean toolchain is not installed, use elan:

```bash
elan toolchain install leanprover/lean4:v4.33.1
```

Skip installation if it is already present. Check the tools:

```bash
git --version
uv --version
uv run --no-project python --version
bun --version
lean --version
```

For the exact Python version used in qualification, explicitly install it with `uv python install 3.13.14` if necessary and select it with `uv run --no-project --python 3.13.14 python ...`. No virtual environment needs to be manually activated. For offline use, install the selected Python and Lean versions in advance.

## 2. Native Bun and independent Python

Run the native Bun verification suite:

```bash
bun test ./bun-tests/codex.test.mjs
```

Expected: **6 passing tests**, zero failures. The tests cover the six fixed computational streams and selected failure boundaries. No package installation step is needed.

Run the independent Python regression suite:

```bash
uv run --no-project python -m unittest discover -s tests -v
```

Expected: **44 tests**, ending in `OK`. The real timeout regression deliberately exercises a five-second subprocess timeout; this is expected and must not be removed merely to improve total test time.

To run just the timeout regression:

```bash
uv run --no-project python -m unittest discover \
    -s tests -p test_codex_timeout.py -v
```

Expected: five passing tests, including partial stdout/stderr preservation.

## 3. Verify the mathematical proofs

```bash
lean proofs/Invariant.lean
```

Expected exit status zero and:

```text
INVARIANT_FORMAL_AUDIT_COMPLETE theorems=28
```

The audited theorem exports and their transitive axiom dependencies are printed. No theorem in the qualified release depended on `sorryAx` or `Classical.choice`. This is a model-level proof audit, not a proof of the Python/Bun implementations or external donor production code. See [proof scope](proofs/README.md).

## 4. Discover and falsify with THE HUNTER

Execute the finite-state automated invariant hunt:

```bash
uv run --no-project python -m hunter hunt \
    examples/hunt-finite.json > /tmp/hunt-finite.json

uv run --no-project python -m hunter verify \
    /tmp/hunt-finite.json
```

Repeat for the exact integer matrix laboratory:

```bash
uv run --no-project python -m hunter hunt \
    examples/hunt-matrices.json > /tmp/hunt-matrices.json

uv run --no-project python -m hunter verify \
    /tmp/hunt-matrices.json
```

Each verification must return exit status zero and `HUNT_RECEIPT_VERIFIED`. Use fresh output filenames if you want to retain earlier runs; shell redirection replaces an existing file.

| Example | Hypotheses | Comparisons | Holds on domain | Refuted |
| --- | ---: | ---: | ---: | ---: |
| Finite states | 30 | 101 | 12 | 18 |
| Integer matrices | 12 | 48 | 9 | 3 |

Inspect the generated evidence:

```bash
uv run --no-project python -m json.tool /tmp/hunt-finite.json
uv run --no-project python -m json.tool /tmp/hunt-matrices.json
```

Expected release receipt payload digests:

```text
finite:   7a7599ae2677f74cfea2f526baf5cd00f226e53c48a8e2698c5c95835d3ff9b9
matrices: fdb46703b0dcf2a6a51d2d42b6d2d11dc941382e66a6e8b3ed8f3827340336c3
```

These are `receipt_sha256` values inside the JSON, not the SHA-256 of the serialized file. The verifier recomputes the entire admitted search.

To experiment, copy an example to a new path outside the checkout, edit its JSON tables, and hunt that model. Consult [THE HUNTER](docs/HUNTER.md) for the input schema and resource limits. Finite surviving candidates and refuted counterexamples must both be retained; no automatic production or theorem admission follows.

## 5. Compare the computational runtimes

```bash
uv run --no-project python -m scripts.compare_runtimes \
    --repeat 5
```

The comparison returns JSON and must exit successfully with `"status": "pass"`. Every trial must reproduce all six digests and the expected coverage counts.

| Stream | Cases per invocation |
| --- | ---: |
| INV-001 | 115 |
| INV-002 | 1,703 |
| INV-003 | 13 |
| INV-004-float | 15,934 |
| INV-004-int | 792 |
| INV-005 | 8,404 |
| Total | 26,961 |

The qualified host reported Python 3.13.14 at 1,679.821 ms and Bun 1.4.5 at 1,254.613 ms median, a 1.339× runtime ratio or 25.31% reduction in elapsed time. Results on your system will differ; the gate requires computational parity, not a speedup threshold. Retain raw times and failed attempts instead of discarding them.

An optional Mirror Walk characterization is also available:

```bash
uv run --no-project python -m scripts.characterize_mirror --repetitions 7
```

The latter measures the Python full/reduced walk with all-step probability readout and digesting; it is a different workload from BUN-001.

## 6. Verify the complete Codex catalog

```bash
uv run --no-project python -m scripts.check_codex
```

Expected marker includes:

```text
CODEX_INTEGRITY_OK records=5 frozen_files=45
```

The actual marker continues with the evidence-source count and `hunter_replays=2`. The checker verifies frozen historical files, exact catalog evidence updates, source bindings and both original Hunter receipts. It needs the pinned Git history, not just the current files.

## 7. Prepare the qualified OPT checkout

The independent Python, Bun, Lean, Hunter and standalone Codex checks do not require OPT. The integrated release gate does.

If you do not have OPT locally, clone it with full history:

```bash
git clone https://github.com/QSOLKCB/OPT.git "$HOME/OPT"
```

For an existing checkout, first preserve your local changes. Fetch the qualified commit and switch to it; no reset or forced deletion is necessary:

```bash
git -C "$HOME/OPT" status --short
git -C "$HOME/OPT" fetch origin
git -C "$HOME/OPT" switch --detach 130eb90c1889d89bab19df27b3afd68e5f06796c
git -C "$HOME/OPT" rev-parse HEAD
git -C "$HOME/OPT" rev-parse HEAD^{tree}
```

Expected:

```text
130eb90c1889d89bab19df27b3afd68e5f06796c
c9816e14b8cdc76d125cfda7a97fe4c0de22e5bf
```

The whole OPT tree must match the qualified snapshot. Do not assume that current OPT main or an arbitrary release tag has that tree. A separate worktree or clone is also suitable; pass its path to `--opt-root`.

From the INVARIANT checkout:

```bash
uv run --no-project python -m scripts.check_convergence \
    --opt-root "$HOME/OPT"
```

Expected:

```text
CONVERGENCE_BINDINGS_VERIFIED source_files=14 target_files=9
Integrity and ancestry only; no production admission or performance claim.
```

Optionally run the OPT catalog and full regression suite separately:

```bash
(
    cd "$HOME/OPT" &&
    uv run --no-project python scripts/check_catalog.py &&
    uv run --no-project python -m unittest discover -s tests -v
)
```

Expected: 33 catalog records, five frozen, and 173 passing tests. The subshell returns to the INVARIANT directory afterwards.

## 8. Execute the integrated release gate

Make sure both checkouts are clean, all tools are already installed and the two pinned commits are available. Run this from INVARIANT:

```bash
uv run --no-project python -m scripts.qualify_codex \
    --opt-root "$HOME/OPT" \
    --receipt "$HOME/invariant-qualification-$(date +%Y%m%d-%H%M%S).json" \
    --repeat 5
```

Expected successful output:

```text
PASS: python-version
PASS: uv-version
PASS: bun-version
PASS: lean-version
PASS: codex-integrity
PASS: native-bun
PASS: python-oracle
PASS: cross-runtime
PASS: lean
PASS: opt-catalog
PASS: opt-reference
PASS: convergence
INVARIANT_CODEX_QUALIFIED receipt_sha256=...
```

The runner checks the exact OPT tree, executes all twelve gates, reruns four focused OPT transfer tests and checks both checkout snapshots again. It does not rerun the entire historical 173-test OPT suite automatically, create a release or tag, or install software.

Receipts must be outside both checkouts. They are created exclusively and cannot overwrite a previous receipt. The payload records both Git identities, tracked-file SHA-256 inventories, command results, logs, elapsed times and timeout evidence. A failed gate stops qualification and preserves diagnostics. Abrupt termination can leave an incomplete receipt; that does not qualify.

A fresh run will have a different receipt digest because its paths, versions and timing samples are recorded. The original owner-reported qualification payload digest was:

```text
bd2f1b37b156c8984d4d2abd92e4779289a9c001a40296d4863ab737c9c726ab
```

## 9. Inspect and verify a qualification receipt

Use the exact receipt path from your run in place of the example:

```bash
uv run --no-project python - "$HOME/invariant-qualification-YYYYMMDD-HHMMSS.json" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

receipt = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
seal = receipt.pop("receipt_sha256")
payload = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()
if hashlib.sha256(payload).hexdigest() != seal:
    raise SystemExit("Receipt payload digest mismatch")

print("Receipt digest:", seal)
print("Status:", receipt["status"])
for gate in receipt["gates"]:
    print(gate["name"], gate.get("outcome"), gate.get("exit_code"))

if receipt["status"] != "pass":
    print("Failure:", receipt.get("error"))
    raise SystemExit(1)

gate = next(g for g in receipt["gates"] if g["name"] == "cross-runtime")
report = json.loads(gate["stdout"])
if report["status"] != "pass":
    raise SystemExit("Cross-runtime report failed")
for name, version in report["versions"].items():
    print(name, version, f'{report["median_ns"][name] / 1e6:.3f} ms')
py, bun = (report["median_ns"][name] for name in ("python", "bun"))
print(f"Python/Bun ratio: {py / bun:.3f}x")
print(f"Bun elapsed-time reduction: {(1 - bun / py) * 100:.2f}%")
for name, result in report["workload"].items():
    print(name, result["cases"], result["sha256"])
PY
```

This checks the receipt payload digest and reports the recorded result. It is not an authenticity check or a replacement for re-executing the gates. Inspect the individual gate logs and raw samples when auditing a failure.

## 10. Troubleshooting and research boundaries

| Symptom | Action |
| --- | --- |
| `fatal: not a git repository` | Change into the INVARIANT clone before running commands. |
| Git rejects an old PR branch | The branch may have been deleted after merge; use the release tag for reproduction. |
| Missing historical commit/tree | Fetch full history; do not substitute unrelated commits or hashes. |
| Lean toolchain already installed | Skip installation, confirm `lean --version` and run the audit. |
| Bun or Python command not found | Install the relevant tool separately and ensure it is on PATH. |
| Dirty checkout | Preserve local edits before selecting the release or use a fresh clone; do not discard work blindly. |
| OPT tree differs | Use the pinned merged commit in section 7. |
| Receipt already exists | Choose a new external filename; retain the earlier evidence. |
| Timeout or parity mismatch | Inspect the captured stdout/stderr and preserve the failed receipt. Do not weaken the gate or claim performance. |

The proof models, finite tests, work counts, historical donor observations and target performance are separate claims. Read the [methodology](METHODOLOGY.md), the individual [catalog records](CATALOG.json) and [agent instructions](AGENTS.md) before proposing a transfer or changing a qualification boundary.

**QSOL-IMC — Correctness outranks speed.**
