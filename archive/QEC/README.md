# QEC historical index

This is a source index, not a claim of freshly executed QEC tests. Original source remains in QSOLKCB/QEC.

| Catalog ID | Historical source | Resolved commit |
| --- | --- | --- |
| INV-001 | [v68.4.1](https://github.com/QSOLKCB/QEC/releases/tag/v68.4.1) | 5b7f5213cb7360a63c826071c89a4e2a5849f633 |
| INV-002 | [v68.5.0](https://github.com/QSOLKCB/QEC/releases/tag/v68.5.0) | 55af6343c7fcea4cea7af4affd280178d3a5dc5b |
| INV-003 | [v68.6.2](https://github.com/QSOLKCB/QEC/releases/tag/v68.6.2) | 8aa05ddf2a79a5a7ada9ad1836f44b0b99183130 |

The v68.5.0 release calls trace-indexed sign/CRC reuse QSOL-BP-INV-002, while the later [registry](https://github.com/QSOLKCB/QEC/blob/27bbc798c4e38138ca5b0fff70b15c3271a1917d/docs/architecture/INV.md) (blob eb69041ef2c9570cda41ed9d07924ace653dbd16) calls sign-vector purity QSOL-BP-INV-001. Preserve both identifiers; the independent catalog IDs are not replacements for upstream names. The registry's INV-003 description also precedes the v68.6.2 hardening of the cache key, so the release-specific implementation takes precedence for later reconstruction.

The same registry lists QSOL-PHI-INV-004, QSOL-E8-INV-005, QSOL-OURO-INV-006 and QSOL-SIS2-INV-007. These are historical structural/computational records, not admissions to this catalog. In particular, local INV-004 is reserved for a different candidate (Mirror Walk), not PHI_SCALE_NODE.

[System invariants](https://github.com/QSOLKCB/QEC/blob/27bbc798c4e38138ca5b0fff70b15c3271a1917d/docs/architecture/INVARIANTS.md) (blob 3d5250869faa3ab2218b1cac830c82716385e274) contain design obligations for determinism, boundedness, layering, monotonic safety, reproducibility and compositional safety. They require independent qualification rather than automatic admission.

Source releases report 3,779 passed / 8 skipped for v68.4.1, a reduction of sign evaluations from 81 to 20 for v68.5.0, and 114 passing tests for v68.6.2. These are donor-reported results, not newly reproduced measurements.

Generation I, phase 002 records the [pinned v68.6.2 cache-key audit](cache-key-audit.md). Its unrestricted donor claim is blocked; the conditional theorem and narrower independent reference remain valid. The identifier conflict was also confirmed in the actual v68.5.0 tag registry.
