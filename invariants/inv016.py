"""INV-016: exact instantaneous moving-frame position/velocity transform."""
from fractions import Fraction


def vector(value):
    if type(value) is not tuple or len(value) != 3 or any(
            type(x) not in (int, Fraction) for x in value):
        raise ValueError('expected three exact rational components')
    return tuple(map(Fraction, value))


def cross(a, b):
    return tuple(a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3]
                 for i in range(3))


def multiply(matrix, v):
    return tuple(sum(a*b for a, b in zip(row, v, strict=True)) for row in matrix)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def subtract(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def transform(rotation, origin, origin_velocity, omega, position, velocity, *, inverse=False):
    """R maps local to world; omega is world-expressed angular velocity."""
    if type(rotation) is not tuple or len(rotation) != 3 or type(inverse) is not bool:
        raise ValueError('invalid rotation or direction')
    r = tuple(map(vector, rotation))
    rt = tuple(zip(*r, strict=True))
    if tuple(multiply(r, col) for col in r) != ((1,0,0),(0,1,0),(0,0,1)) or cross(r[0], r[1]) != r[2]:
        raise ValueError('expected proper orthogonal rotation')
    o, u, w, p, v = map(vector, (origin, origin_velocity, omega, position, velocity))
    if inverse:
        offset = subtract(p, o)
        return multiply(rt, offset), multiply(rt, subtract(subtract(v, u), cross(w, offset)))
    offset = multiply(r, p)
    return add(o, offset), add(add(u, multiply(r, v)), cross(w, offset))
