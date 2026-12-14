"""INV-014: exact rational rigid frames with constant origin velocity."""
from fractions import Fraction


def vector(v):
    if type(v) is not tuple or len(v) != 3 or any(
            type(x) not in (int, Fraction) for x in v):
        raise ValueError("expected three exact rational components")
    return tuple(map(Fraction, v))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def transpose(r):
    return tuple(zip(*r, strict=True))


def rotation(r):
    if type(r) is not tuple or len(r) != 3:
        raise ValueError("expected three rotation rows")
    r = tuple(map(vector, r))
    if any(dot(a, b) != int(i == j) for i, a in enumerate(r)
           for j, b in enumerate(r)):
        raise ValueError("not orthogonal")
    a, b, c = r
    det = a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
    if det != 1:
        raise ValueError("not a proper rotation")
    return r


def transform(r, origin, drift, time, position, velocity, *, inverse=False):
    """A to B: p'=R p+o+t u, v'=R v+u. Inverse at same time."""
    r = rotation(r)
    origin, drift, position, velocity = map(vector, (origin, drift, position, velocity))
    if type(time) not in (int, Fraction) or type(inverse) is not bool:
        raise ValueError("invalid time or direction")
    offset = tuple(a + time*b for a, b in zip(origin, drift, strict=True))
    if inverse:
        r = transpose(r)
        position = tuple(a-b for a, b in zip(position, offset, strict=True))
        velocity = tuple(a-b for a, b in zip(velocity, drift, strict=True))
        return tuple(dot(row, position) for row in r), tuple(dot(row, velocity) for row in r)
    return (tuple(dot(row, position)+a for row, a in zip(r, offset, strict=True)),
            tuple(dot(row, velocity)+a for row, a in zip(r, drift, strict=True)))
