"""Independent centered periodic walk, not the tracker renderer."""
from math import sqrt

H = sqrt(0.5)


def _domain(sites, steps, initial):
    if (type(sites) is not int or not 3 <= sites <= 63 or sites % 2 == 0
            or type(steps) is not int or not 0 <= steps <= 256
            or type(initial) is not str or initial not in ('balanced', 'zero')):
        raise ValueError('outside walk domain')


def full(sites, steps, initial='balanced'):
    """Yield full amplitude tuples in order (Re a, Im a, Re b, Im b)."""
    _domain(sites, steps, initial)
    center = sites // 2
    state = [(0.0, 0.0, 0.0, 0.0)] * sites
    state[center] = (H, 0.0, 0.0, H) if initial == 'balanced' else (1.0, 0.0, 0.0, 0.0)
    yield tuple(state)
    for _ in range(steps):
        # Gather form, independently indexing the two incoming sites.
        state = tuple(((state[(x+1) % sites][0] + state[(x+1) % sites][2])*H,
                       (state[(x+1) % sites][1] + state[(x+1) % sites][3])*H,
                       (state[(x-1) % sites][0] - state[(x-1) % sites][2])*H,
                       (state[(x-1) % sites][1] - state[(x-1) % sites][3])*H)
                      for x in range(sites))
        yield state


def real_states(sites, steps, initial='balanced'):
    """Evolve only the real pair, using a scatter recurrence."""
    _domain(sites, steps, initial)
    a, b = [0.0]*sites, [0.0]*sites
    a[sites//2] = H if initial == 'balanced' else 1.0
    yield tuple(a), tuple(b)
    for _ in range(steps):
        na, nb = [0.0]*sites, [0.0]*sites
        for x, (u, v) in enumerate(zip(a, b)):
            na[(x-1) % sites] = (u+v)*H
            nb[(x+1) % sites] = (u-v)*H
        a, b = na, nb
        yield tuple(a), tuple(b)


def reduced(sites, steps, initial='balanced'):
    """Reconstruct the public amplitudes; signed zeros need not agree."""
    for t, (a, b) in enumerate(real_states(sites, steps, initial)):
        if initial == 'zero':
            yield tuple((u, 0.0, v, 0.0) for u, v in zip(a, b))
        else:
            p = -1 if t % 2 else 1
            yield tuple((u, -p*b[sites-1-x], v, p*a[sites-1-x])
                        for x, (u, v) in enumerate(zip(a, b)))


def probabilities(state):
    return tuple(a*a + ai*ai + b*b + bi*bi for a, ai, b, bi in state)


def integer_states(sites, steps, a, b, *, balanced=True):
    """Exact unscaled integer recurrence for coin [[a,b],[b,-a]]."""
    _domain(sites, steps, 'balanced' if balanced else 'zero')
    if type(a) is not int or type(b) is not int or (a == b == 0) or type(balanced) is not bool:
        raise ValueError('invalid integer coin')
    state = [(0, 0, 0, 0)] * sites
    state[sites//2] = (1, 0, 0, 1 if balanced else 0)
    yield tuple(state)
    for _ in range(steps):
        nxt = [[0]*4 for _ in range(sites)]
        for x, row in enumerate(state):
            for j in (0, 1):
                nxt[(x-1) % sites][j] = a*row[j] + b*row[j+2]
                nxt[(x+1) % sites][j+2] = b*row[j] - a*row[j+2]
        state = tuple(map(tuple, nxt))
        yield state
