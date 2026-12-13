"""INV-011 on exact rational event times. Correspondence is a premise."""
from fractions import Fraction


def _q(x):
    if type(x) not in (int, Fraction):
        raise TypeError("use plain integers or fractions")
    return Fraction(x)


def _positive(x):
    x = _q(x)
    if x <= 0:
        raise ValueError("expected positive scale or span")
    return x


def _ordered(times):
    t = tuple(map(_q, times))
    if len(t) < 2 or any(a >= b for a, b in zip(t, t[1:])):
        raise ValueError("need at least two strictly increasing times")
    return t


def ratio(i, j, k):
    """Three time values, in any order. Coincident anchors are undefined."""
    a, b, c = map(_q, (i, j, k))
    if c == a:
        raise ValueError("coincident anchors")
    return (b - a) / (c - a)


def coordinates(times):
    t = _ordered(times)
    return tuple((x - t[0]) / (t[-1] - t[0]) for x in t)


def transform(times, scale, offset):
    a, b = _positive(scale), _q(offset)
    return tuple(a * x + b for x in _ordered(times))


def reconstruct(vector, start, end):
    v = _ordered(vector)
    if (v[0], v[-1]) != (0, 1):
        raise ValueError("expected normalized endpoints")
    return transform(v, _q(end) - _q(start), start)


def compose(first, second):
    """Return parameters for second after first."""
    a, b = first
    c, d = second
    return _positive(c) * _positive(a), _q(c) * _q(b) + _q(d)


def witness(source, target):
    """Unique (scale, offset) for the given pairing, or None."""
    x, y = _ordered(source), _ordered(target)
    if coordinates(x) != coordinates(y):
        return None
    a = (y[-1] - y[0]) / (x[-1] - x[0])
    return a, y[0] - a * x[0]
