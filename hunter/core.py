"""Bounded finite-domain candidate discovery. No arbitrary code execution."""
import hashlib
import json
import re
from pathlib import Path

MAX_STATES = 256
MAX_NAMES = 16
MAX_MATRIX = 8
MAX_INTEGER = 10**6
MAX_BYTES = 1 << 20
NAME = re.compile(r'[A-Za-z][A-Za-z0-9_]{0,31}', re.ASCII)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('ascii')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def load(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError('input exceeds byte limit')

    def pairs(entries):
        result = {}
        for k, v in entries:
            if k in result:
                raise ValueError('duplicate JSON key')
            result[k] = v
        return result

    def reject(_):
        raise ValueError('only exact integer JSON numbers are admitted')

    try:
        return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs,
                          parse_float=reject, parse_constant=reject)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError('invalid JSON input') from exc


def _fields(value, fields):
    if type(value) is not dict or set(value) != set(fields):
        raise ValueError('unexpected or missing fields')


def _named(value, minimum=0):
    if (type(value) is not dict or not minimum <= len(value) <= MAX_NAMES
            or any(type(k) is not str or not NAME.fullmatch(k) for k in value)):
        raise ValueError('invalid named collection')


def _vector(value, n, lo, hi):
    if (type(value) is not list or len(value) != n
            or any(type(v) is not int or not lo <= v <= hi for v in value)):
        raise ValueError('invalid integer vector')


def _finite(spec):
    _fields(spec, ('schema', 'kind', 'next', 'observations', 'maps', 'target'))
    t = spec['next']
    if type(t) is not list or not 1 <= len(t) <= MAX_STATES:
        raise ValueError('invalid state count')
    n = len(t)
    _vector(t, n, 0, n-1)
    obs, maps = spec['observations'], spec['maps']
    _named(obs, 1)
    _named(maps)
    if type(spec['target']) is not str or spec['target'] not in obs:
        raise ValueError('unknown target')
    for values in obs.values():
        _vector(values, n, -MAX_INTEGER, MAX_INTEGER)
    for values in maps.values():
        _vector(values, n, 0, n-1)
        if len(set(values)) != n:
            raise ValueError('symmetry map must be a permutation')
    return n


def _matrices(spec):
    _fields(spec, ('schema', 'kind', 'operators'))
    ops = spec['operators']
    _named(ops, 2)
    first = next(iter(ops.values()))
    if type(first) is not list or not 1 <= len(first) <= MAX_MATRIX:
        raise ValueError('invalid matrix dimension')
    n = len(first)
    for matrix in ops.values():
        if type(matrix) is not list or len(matrix) != n:
            raise ValueError('matrices must have equal square dimensions')
        for row in matrix:
            _vector(row, n, -MAX_INTEGER, MAX_INTEGER)
    return n


def _check(name, comparisons):
    count = 0
    witness = None
    for location, left, right in comparisons:
        count += 1
        if left != right and witness is None:
            witness = {'location': location, 'left': left, 'right': right}
    return {'hypothesis': name, 'checks': count, 'counterexample': witness,
            'status': 'refuted' if witness is not None else 'holds_on_domain'}


def _implication(name, keys, values):
    # One representative per key is sufficient to check every same-key pair.
    first = {}
    def comparisons():
        for i, (key, value) in enumerate(zip(keys, values)):
            if key in first:
                j = first[key]
                yield [j, i], values[j], value
            else:
                first[key] = i
    result = _check(name, comparisons())
    counts = {}
    for key in keys:
        counts[key] = counts.get(key, 0) + 1
    result['distinct_keys'] = len(counts)
    result['singleton_keys'] = sum(v == 1 for v in counts.values())
    return result


def _finite_results(spec, n):
    t, obs, maps = spec['next'], spec['observations'], spec['maps']
    target = obs[spec['target']]
    results = []
    for name, values in sorted(obs.items()):
        results.append(_check('conserved:' + name,
                              (([i, t[i]], values[i], values[t[i]]) for i in range(n))))
        results.append(_implication('sufficient_key:' + name, values, target))
        results.append(_implication('necessary_discriminator:' + name, target, values))
    for name, mapping in sorted(maps.items()):
        results.append(_check('commutes:' + name,
                              (([i], t[mapping[i]], mapping[t[i]]) for i in range(n))))
        for obs_name, values in sorted(obs.items()):
            for sign, label in ((1, 'invariant'), (-1, 'anti_invariant')):
                results.append(_check(label + ':' + name + ':' + obs_name,
                                      (([i], values[mapping[i]], sign*values[i]) for i in range(n))))
    return results


def _multiply(a, b, n):
    return [[sum(a[i][k]*b[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def _matrix_results(spec, n):
    ops = sorted(spec['operators'].items())
    results = []
    for index, (a_name, a) in enumerate(ops):
        for b_name, b in ops[index+1:]:
            ab, ba = _multiply(a, b, n), _multiply(b, a, n)
            for sign, label in ((1, 'commutes'), (-1, 'anticommutes')):
                results.append(_check(label + ':' + a_name + ':' + b_name,
                                      (([i, j], ab[i][j], sign*ba[i][j])
                                       for i in range(n) for j in range(n))))
    return results


def hunt(spec):
    """Return a deterministic receipt for a complete bounded search."""
    if type(spec) is not dict or spec.get('schema') != 'invariant.hunt.v1':
        raise ValueError('unknown hunt schema')
    kind = spec.get('kind')
    if kind == 'finite':
        results = _finite_results(spec, _finite(spec))
    elif kind == 'matrices':
        results = _matrix_results(spec, _matrices(spec))
    else:
        raise ValueError('unknown hunt kind')
    # Copy the validated data, so later caller mutation cannot change the receipt.
    frozen = json.loads(canonical(spec))
    payload = {'schema': 'invariant.hunt.receipt.v1', 'spec': frozen,
               'input_sha256': digest(frozen),
               'engine_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'results': results, 'hypotheses': len(results),
               'checks': sum(r['checks'] for r in results),
               'claim': 'finite_search_only_no_automatic_admission'}
    return {**payload, 'receipt_sha256': digest(payload)}


def verify(receipt):
    """Recompute the complete search; hashes alone do not establish validity."""
    if type(receipt) is not dict or 'spec' not in receipt:
        return False
    try:
        return canonical(receipt) == canonical(hunt(receipt['spec']))
    except (ValueError, TypeError, RecursionError):
        return False
