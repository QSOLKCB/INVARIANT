# Carrier operations — two preservation contracts

FV-006C motivates two post-v1 extensions. Existing INV-012, INV-014, INV-015 and their evidence remain unchanged.

| Reference | Preserved observable | Additional obligation |
| --- | --- | --- |
| [INV-016](../invariants/INV-016.md) | Instantaneous position and velocity in equivalent rigid frames | Consistent timestamp, rotation, angular velocity and derivative |
| [INV-017](../invariants/INV-017.md) | Disjoint fighter identity partition and exact count | Explicit reinforcement, terminal loss, separate event freshness |

Use the moving-frame reference to compare carrier-local docking anchors and relative velocity in world coordinates. For nonstationary carriers, include the angular term, and test swept moving geometry independently. For launch and recovery use unique serials and a separate durable event identity; the complement alone cannot distinguish a stale command replayed after recovery.

The pinned Free-Vector v0.6.2 donor documents future carrier frames and launch authority. Its v0.6.1 coordinate-frame documentation excludes moving/rotating physics frames and preserves the Vesper threshold counterexample. Neither source establishes a working FV-006C implementation. No game source was copied or modified.

## Reproduction

    UV_OFFLINE=1 uv run --no-project python -m unittest discover -s tests -p 'test_inv01[67].py' -v
    UV_OFFLINE=1 uv run --no-project python -m unittest discover -s tests -v
    bun test
    uv run --no-project python -m scripts.check_codex
    lean proofs/Invariant.lean

Only the eight focused tests ran here. All four tested source/test blobs are bound in the [execution observation](../evidence/INV-016-017-observation.json). The initial non-identity rotation rejection is retained as development negative evidence. Full checkout was blocked by unavailable GitHub DNS; Bun and Lean were unavailable. Full regression, Codex, Lean, donor execution and production transfer remain NOT RUN. The historical release-only qualification has its own frozen checkout. No new formal theorem, performance or novelty claim is made.
