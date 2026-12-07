# Historical cache-key audit — INV-003

Scope: pinned v68.6.2 source only, not current QEC main. Source: [bp_dynamics.py](https://github.com/QSOLKCB/QEC/blob/8aa05ddf2a79a5a7ada9ad1836f44b0b99183130/src/qec/diagnostics/bp_dynamics.py), blob f5e89eb53b4662606d3fc2442459ab3fb0df2649. The original source and release notes remain unmodified.

## A. Lost iteration boundaries and validation bypass

At lines 638–643, flattened float64 bytes are concatenated without row framing. For fixed energy (1.0,2.0), absent corrections and fixed parameters, LLR rows ((1.0,-1.0),(2.0,0.0)) and ((1.0,),(-1.0,2.0,0.0)) encode the same flattened sequence. The first has consistent row widths, the second does not. Lines 705–710 return on a hit before the width validation at 730–738. Therefore a warm cache can bypass an error that a cold evaluation would raise, assuming the valid request completes. This follows from the source; the local model checks byte collision and the new reference rejects the malformed request before lookup.

## B. Lost shape before normalization

Lines 70–78 squeeze and then collapse a rank-two LLR array to row zero. The key instead flattens all entries. For two frames, compare matrices [[1,1],[-1,-1]] and [[1,1],[1,1]] against flat vectors [1,1,-1,-1] and [1,1,1,1], with identical energy and parameters. Key bytes coincide. Normalized traces are respectively two constant positive vectors and two four-element vectors with two sign flips. The source MSI flip-rate calculation (148–161) therefore yields 0 versus 0.5 with a window of at least two. This is a source-derived counterexample between valid shapes, not an executed donor test.

## C. Lost correction-vector dtype

Lines 651–656 convert corrections to flattened float64. Two frames with integer correction rows [2] and [2] collide with two frames with floating rows [2.0] and [2.0]. Lines 321–329 use Hamming weight for integer arrays and L2 norm for nonbinary float arrays. The former has mean norm 1, the latter 2. Use any fixed valid two-frame LLR/energy trace and default window. The local model independently checks equal encoded bytes and the norm distinction; no full QEC invocation is claimed.

## Disposition

Historical universal key-sufficiency statement: blocked by counterexamples. Conditional reuse theorem: retained. Proposed donor remediation would validate first, encode normalized inputs with framing and preserve all dtype/shape distinctions actually observed (or prove a canonical equivalence), bind all effective configuration including classifier thresholds, and independently test cold/warm equality and failure parity. Do not apply the narrow INVARIANT reference as a drop-in decoder cache. No upstream issue, patch, production speedup or current-main defect claim is made.
