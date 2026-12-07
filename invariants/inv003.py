"""Bounded, process-local reuse of one fixed synthetic observation function."""
import math
import struct
from collections import OrderedDict
from copy import deepcopy

from invariants.inv002 import snapshot


def _float_bytes(value):
    if type(value) is not float or not math.isfinite(value):
        raise ValueError('expected finite binary64 float')
    return struct.pack('>d', value)


def key(trace, energy, corrections, window):
    """Validate before lookup; encode every observable input distinction."""
    trace = snapshot(trace)
    if type(energy) is not tuple or len(energy) != len(trace):
        raise ValueError('energy/trace length mismatch')
    if type(window) is not int or window < 1:
        raise ValueError('expected positive integer window')
    e = tuple(_float_bytes(v) for v in energy)
    if corrections is None or (type(corrections) is tuple and not corrections):
        cv = ()
    else:
        if type(corrections) is not tuple or len(corrections) != len(trace):
            raise ValueError('correction/trace length mismatch')
        parts = []
        for row in corrections:
            if type(row) is not tuple or not row:
                raise ValueError('expected nonempty correction row')
            if all(type(v) is int for v in row):
                parts.append(('int', row))
            elif all(type(v) is float for v in row):
                parts.append(('float', tuple(_float_bytes(v) for v in row)))
            else:
                raise ValueError('correction rows must be homogeneous int or float')
        cv = tuple(parts)
    return ('inv003-reference-v1', tuple(tuple(_float_bytes(v) for v in row)
                                        for row in trace), e, cv, window)


def evaluate(trace, energy, corrections=None, window=12):
    """Synthetic observations, deliberately not QEC/CVNE parity."""
    key(trace, energy, corrections, window)
    # Compute from original immutable inputs, not the cache encoding.
    def encode(v):
        return struct.pack('>d', v).hex()

    rows = []
    for row in (corrections or ())[-window:]:
        if type(row[0]) is int:
            rows.append(['int', list(row)])
        else:
            rows.append(['float', [encode(v) for v in row]])
    return {'trace': [[encode(v) for v in row] for row in trace[-window:]],
            'energy': [encode(v) for v in energy[-window:]],
            'corrections': rows, 'window': window}


class Cache:
    """Entry-bounded LRU; single-threaded, fixed function and immutable inputs."""
    def __init__(self, capacity=16):
        if type(capacity) is not int or capacity < 1:
            raise ValueError('expected positive integer capacity')
        self._capacity = capacity
        self._entries = OrderedDict()
        self.hits = self.misses = 0

    def evaluate(self, trace, energy, corrections=None, window=12):
        k = key(trace, energy, corrections, window)
        if k in self._entries:
            self.hits += 1
            self._entries.move_to_end(k)
            return deepcopy(self._entries[k])
        result = evaluate(trace, energy, corrections, window)
        self._entries[k] = deepcopy(result)
        self.misses += 1
        if len(self._entries) > self._capacity:
            self._entries.popitem(last=False)
        return result
