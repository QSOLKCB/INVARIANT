"""Trace-indexed sign/CRC reference; not the QEC metric suite."""
import math
import zlib


def snapshot(trace):
    if type(trace) is not tuple:
        raise ValueError('trace must be a tuple')
    width = len(trace[0]) if trace and type(trace[0]) is tuple else 0
    for row in trace:
        if type(row) is not tuple or not width or len(row) != width:
            raise ValueError('expected fixed-width nonempty tuple rows')
        if any(type(v) is not float or not math.isfinite(v) for v in row):
            raise ValueError('expected finite binary64 floats')
    return trace


def sign_bytes(row):
    return bytes(255 if v < 0.0 else 1 for v in row)


def signature(signs):
    return zlib.crc32(signs) & 0xffffffff


def observe(trace, windows, *, reuse=False):
    """Return five synthetic sign/signature observation streams and work counts."""
    trace = snapshot(trace)
    if type(windows) is not tuple or len(windows) != 5 or any(
        type(w) is not int or w < 1 for w in windows
    ):
        raise ValueError('expected five positive integer windows')
    signs_calls = crc_calls = 0

    def sign(i):
        nonlocal signs_calls
        signs_calls += 1
        return sign_bytes(trace[i])

    def crc(s):
        nonlocal crc_calls
        crc_calls += 1
        return signature(s)

    n = len(trace)
    signs = tuple(sign(i) for i in range(n)) if reuse else None
    sigs = tuple(crc(s) for s in signs) if reuse else None

    def at(i):
        return signs[i] if reuse else sign(i)

    def sig(i):
        return sigs[i] if reuse else crc(sign(i))

    a, b, c, d, e = windows

    def pairs(w):
        return tuple((at(i - 1), at(i)) for i in range(max(1, n - w + 1), n))

    def signatures(w):
        return tuple(sig(i) for i in range(max(0, n - w), n))

    # Final observation plus preceding c rows; no access for empty traces.
    tail = pairs(a)
    cycles = signatures(b)
    lock = (at(n - 1), tuple(at(i) for i in range(max(0, n - c - 1), n - 1))) if n else ()
    oscillation = pairs(d)
    basin = signatures(e)
    return (tail, cycles, lock, oscillation, basin), (signs_calls, crc_calls)
