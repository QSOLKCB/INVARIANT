# Free-Vector — three preservation contracts

This post-v1 research extension keeps INV-012 unchanged and proposes INV-013 and INV-014 for owner review. The founding Codex and its release receipt retain their original scope. The common design discipline is to preserve the declared observable when changing its representation, not to assert a new universal conservation law.

| Record | Declared observable | Change | Boundary |
| --- | --- | --- | --- |
| [INV-012](../invariants/INV-012.md) | Sum of same-unit disjoint commodity accounts | Transfer, including transit | Balanced wrong or repeated transfer still conserves |
| [INV-013](../invariants/INV-013.md) | Entire deterministic state history | Equal normalized command histories | Observation, other inputs and runtime must agree |
| [INV-014](../invariants/INV-014.md) | Physical position and velocity in equivalent coordinates | Reversible rigid-frame transform | Exact rational model; production floating-point, rotating frames and collisions pending |

## INV-012 follow-up: actual donor implementation

The original roadmap evidence remains historical. Free-Vector subsequently implemented finite stocks, cargo, sealed contracts, transit, explicit production and consumption, and a separate credit ledger. The [v0.6.0 economy documentation](https://github.com/QSOLKCB/Free-Vector/blob/51e9333978a649acaa238aad6286a06a65cf643a/docs/ECONOMY.md) (blob ec844044d5af13761a0501589459b0dfe4c5619c) declares 7,002,500 credits before expansion and 25,002,500 after the one-time v3 endowment of 18 new station treasuries. This is a changed accounting boundary, not a failure of closed conservation. The captain receives no grant. The donor [PR #12](https://github.com/QSOLKCB/Free-Vector/pull/12) reports 1,000 accounting histories, 2,000 paid transfers, 4,000 unchanged refusals and 50,000 independently checked freight dispatches. These are donor-reported results, not rerun in this extension. Visible civilian traffic and aggregate freight are still separate. The original INV-012 reference and evidence remain intact.

## Independent qualification

The focused suite reran INV-012 and the two new references: 13 tests passed. The input oracle enumerates paths independently of the table-indexed trace; the frame reference checks forward coordinates in addition to the inverse and tests time-dependent commutation on the restricted dynamics. Neither is a full game integration. See [source-bound execution observation](../evidence/INV-012-014-observation.json).

    UV_OFFLINE=1 uv run --no-project python -m unittest discover -s tests -p 'test_inv01[234].py' -v
    UV_OFFLINE=1 uv run --no-project python -m unittest discover -s tests -v
    bun test
    uv run --no-project python -m scripts.check_codex
    lean proofs/Invariant.lean

Only the focused Python suite ran in the isolated local directory. Full checkout was blocked by unavailable GitHub DNS; Bun and Lean were unavailable. Full suite, Codex integrity, Lean and donor replay are NOT RUN. The frozen integrated release-only qualification must be run on its tagged checkout. No private pilot files are included.

Issues #18 and #19 remain open for independent target qualification and owner review. No claim of universal hardware compatibility, production frame continuity, cross-runtime equality, measured speedup or mathematical novelty.
