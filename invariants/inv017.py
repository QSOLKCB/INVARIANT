"""INV-017: serial fighter lifecycle with an exact identity partition."""
from dataclasses import dataclass, replace

STATES = ('available', 'airborne', 'recovering', 'destroyed')
EDGES = frozenset({('available', 'airborne'), ('airborne', 'recovering'),
                   ('recovering', 'available'), ('available', 'destroyed'),
                   ('airborne', 'destroyed'), ('recovering', 'destroyed')})


def identity(value):
    return type(value) is str and bool(value)


@dataclass(frozen=True)
class Complement:
    initial: frozenset
    reinforcements: frozenset = frozenset()
    available: frozenset = frozenset()
    airborne: frozenset = frozenset()
    recovering: frozenset = frozenset()
    destroyed: frozenset = frozenset()

    def __post_init__(self):
        groups = tuple(getattr(self, name) for name in STATES)
        for group in (self.initial, self.reinforcements, *groups):
            if type(group) is not frozenset or not all(map(identity, group)):
                raise ValueError('expected immutable sets of nonempty string identities')
        admitted = self.initial | self.reinforcements
        if self.initial & self.reinforcements or frozenset().union(*groups) != admitted or sum(map(len, groups)) != len(admitted):
            raise ValueError('not a disjoint partition of the admitted complement')


def new(initial):
    return Complement(initial, available=initial)


def move(state, fighter, destination):
    if type(state) is not Complement or not identity(fighter) or type(destination) is not str or destination not in STATES:
        raise ValueError('invalid lifecycle request')
    source = next((name for name in STATES if fighter in getattr(state, name)), None)
    if (source, destination) not in EDGES:
        raise ValueError('unknown fighter or forbidden transition')
    return replace(state, **{source: getattr(state, source)-{fighter},
                             destination: getattr(state, destination)|{fighter}})


def reinforce(state, fighter):
    if type(state) is not Complement or not identity(fighter) or fighter in state.initial | state.reinforcements:
        raise ValueError('reinforcement requires a fresh identity')
    return replace(state, reinforcements=state.reinforcements|{fighter},
                   available=state.available|{fighter})
