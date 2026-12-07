# External source audit — jdupes

Read-only investigation for INV-GEN-004. Donor: [jbruchon/jdupes](https://github.com/jbruchon/jdupes), commit 248e27277cc3b8ccd9f0ac3602bbaa6cb6144e60, tree 52010e3a0c973d8d59906fd21d074d7fbad72de9. No upstream edits, issues, compiled runs or full compatibility claim.

| Pinned source | Blob | Observation |
| --- | --- | --- |
| [jdupes.c:825–855](https://github.com/jbruchon/jdupes/blob/248e27277cc3b8ccd9f0ac3602bbaa6cb6144e60/jdupes.c#L825-L855) | a2731068e0564005af5b33be190ce6cb862b3a5d | Candidate matching followed by exact confirmation in the ordinary path; quick, partial-only and eligible linked-file modes bypass confirmation. |
| [match.c:340–408](https://github.com/jbruchon/jdupes/blob/248e27277cc3b8ccd9f0ac3602bbaa6cb6144e60/match.c#L340-L408) | 39d23016c089a01977199df143b28f8991bfb6e6 | confirmmatch opens both paths and compares chunks; buffers are reused but the representative content is reread for each ordinary positive confirmation. |
| [checks.c:34–91](https://github.com/jbruchon/jdupes/blob/248e27277cc3b8ccd9f0ac3602bbaa6cb6144e60/checks.c#L34-L91) | c2d691ba874c9d2ee3e09db5650beaa6f73da058 | Size, isolation, device, permissions and linked-file rules precede content comparison. Some pairwise rules are not transitive. |
| [filestat.c:27–58](https://github.com/jbruchon/jdupes/blob/248e27277cc3b8ccd9f0ac3602bbaa6cb6144e60/filestat.c#L27-L58) | 0d3c7be6f633b60059c7a0140f441cdc211df5af | Metadata-based change check exists; option can bypass it. This does not provide an immutable content snapshot. |
| [sort.c:124–158](https://github.com/jbruchon/jdupes/blob/248e27277cc3b8ccd9f0ac3602bbaa6cb6144e60/sort.c#L124-L158) | 80a4bafffa8ebb07b6c26edc787c6d0120c15eba | Sorting can relink the duplicate chain and replace its canonical head. |

## Candidate dispositions

1. **Admit as bounded reference:** monotonic exact prefix partition refinement. Ordinary representative confirmation reads both streams again on each call. A cohort-based block verifier could share that access and skip provably excluded tails. This is a research hypothesis for actual filesystem performance; the independent immutable byte model does not reproduce donor I/O.
2. **Defer:** tail-pointer append invariant. match.c:79–106 traverses the duplicate chain on append. Under append-only, single-owner assumptions, n items incur (n-1)(n-2)/2 successful link traversals; a maintained tail avoids that traversal. But sorting relinks and changes heads, so a production proof needs lifecycle/ownership analysis. No patch proposed.
3. **Reject:** treating matching hashes or eligible pairwise policy edges as exact content equivalence. A discriminator can collide, and cross-argument isolation is nontransitive. Likewise a mutable representative cannot serve as a timeless equality witness. Preserve these distinctions rather than globally unioning candidate pairs.

## Production qualification prerequisites

Use an explicit stable snapshot/ownership contract, preserve all selection and reporting policies, exact comparison on every nonexcluded positive candidate, and fail closed on uncertain reads or mutation. Bound open descriptors and temporary memory; compare against the actual donor for ordinary and special modes, collision buckets, ordering, errors and interrupted work. Measure full lifecycle and OS-level I/O on both warm and cold workloads before recommending adoption. No destructive actions should be part of the reference experiment.
